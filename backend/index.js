const express = require('express');
const app = express();
app.use(express.json({ limit: '1mb' }));
const admin = require('firebase-admin');
const crypto = require('crypto');

const serviceAccount = JSON.parse(process.env.FIREBASE_SERVICE_ACCOUNT || '{}');
if (!serviceAccount.project_id || !serviceAccount.private_key || !serviceAccount.client_email) {
  throw new Error('FIREBASE_SERVICE_ACCOUNT ortam değişkeni eksik veya geçersiz.');
}
if (!process.env.KASA_ACCESS_CODE) {
  throw new Error('KASA_ACCESS_CODE ortam değişkeni tanımlanmalı.');
}
admin.initializeApp({
  credential: admin.credential.cert(serviceAccount),
  projectId: serviceAccount.project_id
});
const db = admin.firestore();
const KASA_ACCESS_CODE = process.env.KASA_ACCESS_CODE;
const cors = (req, res) => {
  res.set('Access-Control-Allow-Origin', '*');
  res.set('Access-Control-Allow-Headers', 'Authorization, Content-Type');
  res.set('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  if (req.method === 'OPTIONS') { res.status(204).send(''); return true; }
  return false;
};
const fail = (res, code, message) => res.status(code).json({ error: message });
const bearer = async (req) => {
  const h = req.get('Authorization') || '';
  if (!h.startsWith('Bearer ')) throw new Error('UNAUTHENTICATED');
  return admin.auth().verifyIdToken(h.slice(7));
};
const n = (v) => Number(v || 0);

// IP, reverse proxy'nin ilettiği istemci adresinden sunucu tarafında alınır.
app.all('/kasaGiris', async (req, res) => {
  if (cors(req, res)) return;
  if (req.method !== 'POST') return fail(res, 405, 'POST gerekli.');
  try {
    if (!req.body || req.body.erisimKodu !== KASA_ACCESS_CODE) return fail(res, 401, 'Erişim kodu hatalı.');
    let ip = (req.get('x-forwarded-for') || req.ip || '').split(',')[0].trim();
    if (ip.startsWith('::ffff:')) ip = ip.slice(7);
    if (!ip) return fail(res, 400, 'IP adresi belirlenemedi.');
    const ipKey = crypto.createHash('sha256').update(ip).digest('hex');
    const indexRef = db.collection('kasa_ip_index').doc(ipKey);
    let kasaId;
    await db.runTransaction(async tx => {
      const indexSnap = await tx.get(indexRef);
      if (indexSnap.exists) {
        kasaId = indexSnap.get('kasaId');
        const kasaRef = db.collection('kasalar').doc(kasaId);
        const kasaSnap = await tx.get(kasaRef);
        if (!kasaSnap.exists) throw new Error('KASA_INDEX_BROKEN');
        tx.update(kasaRef, { sonGiris: admin.firestore.FieldValue.serverTimestamp(), ip });
      } else {
        kasaId = 'KASA-' + crypto.randomBytes(6).toString('hex').toUpperCase();
        const kasaRef = db.collection('kasalar').doc(kasaId);
        tx.create(kasaRef, {
          kasaId, ip, ipHash: ipKey, kasaAdi: 'Kasa ' + kasaId.slice(-4),
          kasaKusuratBakiye: 0, aktif: true,
          olusturulma: admin.firestore.FieldValue.serverTimestamp(),
          sonGiris: admin.firestore.FieldValue.serverTimestamp()
        });
        tx.create(indexRef, { kasaId, ip, olusturulma: admin.firestore.FieldValue.serverTimestamp() });
      }
    });
    const uid = 'kasa_' + ipKey;
    const customToken = await admin.auth().createCustomToken(uid, { role: 'kasa', kasaId, ipKey });
    res.json({ kasaId, customToken });
  } catch (e) { console.error(e); fail(res, 500, 'Kasa girişi tamamlanamadı.'); }
});

app.all('/qrOlustur', async (req, res) => {
  if (cors(req, res)) return;
  try {
    const user = await bearer(req);
    if (user.role !== 'kasa' || !user.kasaId) return fail(res, 403, 'Kasa yetkisi gerekli.');
    const tutar = Math.round(n(req.body.tutar) * 100) / 100;
    if (!(tutar > 0) || req.body.kasaId !== user.kasaId) return fail(res, 400, 'Tutar veya kasa kimliği geçersiz.');
    const ref = db.collection('qr_odemeler').doc(crypto.randomBytes(20).toString('hex'));
    const expiresAt = admin.firestore.Timestamp.fromMillis(Date.now() + 3 * 60 * 1000);
    await ref.create({
      islemId: ref.id, kasaId: user.kasaId, kasaAdi: 'Kasa ' + user.kasaId.slice(-4),
      tutar, kart: n(req.body.kart), fark: n(req.body.fark),
      nakit: n(req.body.nakit), urunler: Array.isArray(req.body.urunler) ? req.body.urunler : [],
      farkHedefi: req.body.farkHedefi === 'kasa' ? 'kasa' : 'kart',
      durum: 'bekliyor', uid: null,
      olusturulma: admin.firestore.FieldValue.serverTimestamp(), sonKullanma: expiresAt
    });
    res.json({ islemId: ref.id, qrMetni: ref.id, sonKullanma: expiresAt.toMillis() });
  } catch (e) { console.error(e); fail(res, 401, 'QR talebi oluşturulamadı.'); }
});

app.all('/qrDurum/:id', async (req, res) => {
  if (cors(req, res)) return;
  try {
    const user = await bearer(req);
    if (user.role !== 'kasa') return fail(res, 403, 'Kasa yetkisi gerekli.');
    const id = req.path.split('/').filter(Boolean).pop();
    const snap = await db.collection('qr_odemeler').doc(id).get();
    if (!snap.exists || snap.get('kasaId') !== user.kasaId) return fail(res, 404, 'İşlem bulunamadı.');
    res.json({ durum: snap.get('durum'), uid: snap.get('uid') || null });
  } catch (e) { fail(res, 401, 'Yetkilendirme başarısız.'); }
});

app.all('/qrBilgi', async (req, res) => {
  if (cors(req, res)) return;
  try {
    await bearer(req);
    const id = req.body.islemId;
    const snap = await db.collection('qr_odemeler').doc(id).get();
    if (!snap.exists) return fail(res, 404, 'Ödeme isteği bulunamadı.');
    const d = snap.data();
    if (d.durum !== 'bekliyor' || d.sonKullanma.toMillis() < Date.now()) return fail(res, 410, 'QR süresi dolmuş.');
    res.json({ islemId: id, tutar: d.tutar, kasaAdi: d.kasaAdi, durum: d.durum });
  } catch (e) { fail(res, 401, 'QR bilgisi alınamadı.'); }
});

// Cüzdan kullanıcısından başka bir kullanıcıya para talebi gönderme.
app.all('/paraIstegiOlustur', async (req, res) => {
  if (cors(req, res)) return;
  if (req.method !== 'POST') return fail(res, 405, 'POST gerekli.');
  try {
    const user = await bearer(req);
    const tutar = Math.round(n(req.body.tutar) * 100) / 100;
    const aliciUid = String(req.body.aliciUid || '').trim();
    if (!aliciUid || !(tutar > 0) || !Number.isFinite(tutar)) return fail(res, 400, 'Alıcı veya tutar geçersiz.');
    const ownCards = await db.collection('kartlar').where('authUid', '==', user.uid).limit(1).get();
    if (ownCards.empty) return fail(res, 404, 'Hesabına bağlı cüzdan bulunamadı.');
    const gonderenUid = String(ownCards.docs[0].get('uid') || '');
    if (!gonderenUid || gonderenUid === aliciUid) return fail(res, 400, 'Kendinden para isteyemezsin.');
    const recipients = await db.collection('kartlar').where('uid', '==', aliciUid).limit(1).get();
    if (recipients.empty || recipients.docs[0].get('aktif') === false) return fail(res, 404, 'Alıcı cüzdanı bulunamadı veya pasif.');
    const ref = db.collection('para_istekleri').doc();
    await ref.create({
      gonderenUid, aliciUid, tutar, durum: 'bekliyor',
      olusturulma: admin.firestore.FieldValue.serverTimestamp()
    });
    res.json({ success: true, istekId: ref.id });
  } catch (e) {
    console.error(e);
    fail(res, 400, 'Para isteği oluşturulamadı.');
  }
});

// Kullanıcının gelen ve gönderdiği para isteklerini listeleme.
app.all('/paraIstekleri', async (req, res) => {
  if (cors(req, res)) return;
  try {
    const user = await bearer(req);
    const cards = await db.collection('kartlar').where('authUid', '==', user.uid).limit(1).get();
    if (cards.empty) return fail(res, 404, 'Cüzdan bulunamadı.');
    const uid = String(cards.docs[0].get('uid') || '');
    const [incoming, outgoing] = await Promise.all([
      db.collection('para_istekleri').where('aliciUid', '==', uid).limit(50).get(),
      db.collection('para_istekleri').where('gonderenUid', '==', uid).limit(50).get()
    ]);
    const pack = (doc, incomingSide) => {
      const d = doc.data();
      return {
        id: doc.id, tutar: n(d.tutar), durum: d.durum,
        gonderenUid: d.gonderenUid || '', aliciUid: d.aliciUid || '',
        olusturulma: d.olusturulma && d.olusturulma.toMillis ? d.olusturulma.toMillis() : 0
      };
    };
    res.json({
      gelen: incoming.docs.map(d => pack(d, true)).sort((a,b) => b.olusturulma-a.olusturulma),
      giden: outgoing.docs.map(d => pack(d, false)).sort((a,b) => b.olusturulma-a.olusturulma)
    });
  } catch (e) {
    console.error(e);
    fail(res, 401, 'Para istekleri alınamadı.');
  }
});

// Yalnızca talebin alıcısı kabul veya ret verebilir.
app.all('/paraIstegiCevapla', async (req, res) => {
  if (cors(req, res)) return;
  if (req.method !== 'POST') return fail(res, 405, 'POST gerekli.');
  try {
    const user = await bearer(req);
    const id = String(req.body.istekId || '');
    const kabul = req.body.kabul === true;
    if (!id) return fail(res, 400, 'İstek kimliği gerekli.');
    const ownCards = await db.collection('kartlar').where('authUid', '==', user.uid).limit(1).get();
    if (ownCards.empty) return fail(res, 404, 'Cüzdan bulunamadı.');
    const aliciUid = String(ownCards.docs[0].get('uid') || '');
    const requestRef = db.collection('para_istekleri').doc(id);
    const requestSnap = await requestRef.get();
    if (!requestSnap.exists) return fail(res, 404, 'Para isteği bulunamadı.');
    const requestData = requestSnap.data();
    if (requestData.aliciUid !== aliciUid) return fail(res, 403, 'Bu isteği yanıtlama yetkin yok.');
    if (requestData.durum !== 'bekliyor') return fail(res, 409, 'Bu istek daha önce yanıtlanmış.');
    if (!kabul) {
      await requestRef.update({ durum: 'reddedildi', yanitZamani: admin.firestore.FieldValue.serverTimestamp() });
      return res.json({ success: true, durum: 'reddedildi' });
    }
    const amount = Math.round(n(requestData.tutar) * 100) / 100;
    if (!(amount > 0)) return fail(res, 400, 'İstek tutarı geçersiz.');
    const senderQuery = await db.collection('kartlar').where('uid', '==', requestData.gonderenUid).limit(1).get();
    const receiverQuery = await db.collection('kartlar').where('uid', '==', aliciUid).limit(1).get();
    if (senderQuery.empty || receiverQuery.empty) return fail(res, 404, 'Cüzdanlardan biri bulunamadı.');
    // gonderenUid talebi oluşturan; aliciUid ödemeyi yapacak kişidir.
    const requesterRef = senderQuery.docs[0].ref;
    const payerRef = receiverQuery.docs[0].ref;
    const requesterTxRef = db.collection('islemler').doc();
    const payerTxRef = db.collection('islemler').doc();
    let requesterBalance = 0;
    let payerBalance = 0;
    await db.runTransaction(async tx => {
      const [freshRequest, requesterSnap, payerSnap] = await Promise.all([
        tx.get(requestRef), tx.get(requesterRef), tx.get(payerRef)
      ]);
      if (!freshRequest.exists || freshRequest.get('durum') !== 'bekliyor') throw new Error('REQUEST_ALREADY_HANDLED');
      if (freshRequest.get('aliciUid') !== aliciUid) throw new Error('NOT_REQUEST_RECIPIENT');
      if (!requesterSnap.exists || !payerSnap.exists ||
          requesterSnap.get('aktif') === false || payerSnap.get('aktif') === false) throw new Error('WALLET_INACTIVE');
      const oldRequester = n(requesterSnap.get('bakiye'));
      const oldPayer = n(payerSnap.get('bakiye'));
      if (oldPayer < amount) throw new Error('INSUFFICIENT_BALANCE');
      requesterBalance = Math.round((oldRequester + amount) * 100) / 100;
      payerBalance = Math.round((oldPayer - amount) * 100) / 100;
      tx.update(requesterRef, { bakiye: requesterBalance });
      tx.update(payerRef, { bakiye: payerBalance });
      tx.update(requestRef, { durum: 'onaylandi', yanitZamani: admin.firestore.FieldValue.serverTimestamp() });
      const now = new Date();
      const date = now.toISOString().slice(0, 10);
      const time = now.toISOString().slice(11, 19);
      tx.create(requesterTxRef, {
        uid: requestData.gonderenUid, islem: 'Gelen para isteği ödemesi',
        miktar: amount, bakiye: requesterBalance, aciklama: 'Ödeyen: ' + aliciUid,
        tarih: date, saat: time
      });
      tx.create(payerTxRef, {
        uid: aliciUid, islem: 'Giden para isteği ödemesi',
        miktar: amount, bakiye: payerBalance, aciklama: 'Para isteği: ' + requestData.gonderenUid,
        tarih: date, saat: time
      });
    });
    res.json({ success: true, durum: 'onaylandi', isteyenYeniBakiye: requesterBalance, odeyenYeniBakiye: payerBalance });
  } catch (e) {
    const m = e.message || '';
    console.error(e);
    if (m === 'INSUFFICIENT_BALANCE') return fail(res, 409, 'Gönderen kullanıcının bakiyesi yetersiz.');
    if (m === 'REQUEST_ALREADY_HANDLED') return fail(res, 409, 'Bu istek daha önce yanıtlanmış.');
    if (m === 'NOT_REQUEST_RECIPIENT') return fail(res, 403, 'Bu isteği yanıtlama yetkin yok.');
    fail(res, 400, 'Para isteği tamamlanamadı.');
  }
});

app.all('/qrOdemeOnayla', async (req, res) => {
  if (cors(req, res)) return;
  try {
    const user = await bearer(req);
    const uid = user.uid;
    const id = req.body.islemId;
    const qrRef = db.collection('qr_odemeler').doc(id);
    const cards = await db.collection('kartlar').where('authUid', '==', uid).limit(1).get();
    if (cards.empty) return fail(res, 404, 'Hesabına bağlı kart bulunamadı.');
    const cardRef = cards.docs[0].ref;
    let newBalance = 0;
    await db.runTransaction(async tx => {
      const [qrSnap, cardSnap] = await Promise.all([tx.get(qrRef), tx.get(cardRef)]);
      if (!qrSnap.exists || qrSnap.get('durum') !== 'onay_bekliyor') throw new Error('QR_NOT_PENDING');
      if (qrSnap.get('uid') !== uid) throw new Error('QR_NOT_OWNED_BY_USER');
      if (qrSnap.get('sonKullanma').toMillis() < Date.now()) throw new Error('QR_EXPIRED');
      if (!cardSnap.exists || cardSnap.get('aktif') === false) throw new Error('CARD_INACTIVE');
      const balance = n(cardSnap.get('bakiye'));
      const amount = n(qrSnap.get('tutar'));
      const fark = n(qrSnap.get('fark'));
      const hedef = qrSnap.get('farkHedefi');
      let kasaSnap = null;
      let kasaRef = null;
      if (hedef === 'kasa' && fark > 0) {
        kasaRef = db.collection('kasalar').doc(qrSnap.get('kasaId'));
        kasaSnap = await tx.get(kasaRef);
        if (!kasaSnap.exists) throw new Error('KASA_NOT_FOUND');
      }
      if (balance < amount) throw new Error('INSUFFICIENT_BALANCE');
      newBalance = Math.round((balance - amount + (hedef === 'kart' ? fark : 0)) * 100) / 100;
      tx.update(cardRef, { bakiye: newBalance });
      if (kasaSnap) {
        tx.update(kasaRef, { kasaKusuratBakiye: Math.round((n(kasaSnap.get('kasaKusuratBakiye')) + fark) * 100) / 100 });
      }
      tx.update(qrRef, { durum: 'odendi', uid, odemeZamani: admin.firestore.FieldValue.serverTimestamp() });
      const txRef = db.collection('islemler').doc();
      // Mobil uygulama ve Python kasa geçmişi kart UID'si üzerinden sorgular.
      // Firebase Auth UID'si ayrı alanda korunur.
      const cardUid = cardSnap.get('uid') || cardRef.id;
      tx.set(txRef, { uid: cardUid, authUid: uid, islem: 'QR ALIŞVERİŞ', miktar: amount, bakiye: newBalance,
        aciklama: 'QR işlem: ' + id, tarih: new Date().toISOString().slice(0,10),
        saat: new Date().toISOString().slice(11,19) });
    });
    res.json({ success: true, yeniBakiye: newBalance });
  } catch (e) {
    const m = e.message || '';
    const status = m === 'INSUFFICIENT_BALANCE' ? 409 : (m === 'QR_EXPIRED' ? 410 : 400);
    fail(res, status, m || 'Ödeme onaylanamadı.');
  }
});


// Render / Express sunucusu
app.get('/', (_req, res) => res.json({ service: 'MobilCuzdan API', status: 'online' }));
app.get('/health', (_req, res) => res.json({ status: 'ok' }));

const PORT = process.env.PORT || 10000;
app.listen(PORT, '0.0.0.0', () => {
  console.log('MobilCuzdan API listening on port ' + PORT);
});
