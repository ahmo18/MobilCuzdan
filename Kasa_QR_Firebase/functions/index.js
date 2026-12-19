const { onRequest } = require('firebase-functions/v2/https');
const { defineSecret } = require('firebase-functions/params');
const admin = require('firebase-admin');
const crypto = require('crypto');

admin.initializeApp();
const db = admin.firestore();
const kasaCode = defineSecret('KASA_ACCESS_CODE');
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
exports.kasaGiris = onRequest({ region: 'us-central1', secrets: [kasaCode] }, async (req, res) => {
  if (cors(req, res)) return;
  if (req.method !== 'POST') return fail(res, 405, 'POST gerekli.');
  try {
    if (!req.body || req.body.erisimKodu !== kasaCode.value()) return fail(res, 401, 'Erişim kodu hatalı.');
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

exports.qrOlustur = onRequest({ region: 'us-central1' }, async (req, res) => {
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
    res.json({ islemId: ref.id, qrMetni: 'pospay://pay/' + ref.id, sonKullanma: expiresAt.toMillis() });
  } catch (e) { console.error(e); fail(res, 401, 'QR talebi oluşturulamadı.'); }
});

exports.qrDurum = onRequest({ region: 'us-central1' }, async (req, res) => {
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

exports.qrBilgi = onRequest({ region: 'us-central1' }, async (req, res) => {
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

exports.qrOdemeOnayla = onRequest({ region: 'us-central1' }, async (req, res) => {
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
      if (!qrSnap.exists || qrSnap.get('durum') !== 'bekliyor') throw new Error('QR_NOT_PENDING');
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
      tx.set(txRef, { uid, islem: 'QR ALIŞVERİŞ', miktar: amount, bakiye: newBalance,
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
