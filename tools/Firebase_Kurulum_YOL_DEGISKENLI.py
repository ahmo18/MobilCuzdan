# MobilCuzdan - Firebase kimlik yapisi gecisi
# Gereksinim: pip install firebase-admin
# serviceAccountKey.json dosyanizi bu dosyayla ayni klasore koyabilir
# veya calistirinca tam yolunu girebilirsiniz.

import os
import sys
import firebase_admin
from firebase_admin import credentials, firestore, auth

PROJECT_ID = "FIREBASE_PROJECT_ID_CONFIGURE_LOCALLY"

# Service Account JSON dosyanin tam yolunu buraya yaz.
# Ornek: r"C:\Users\birol\Downloads\serviceAccountKey.json"
SERVICE_ACCOUNT_PATH = r""


def alan_veri(doc, alan, varsayilan=None):
    return doc.get(alan, varsayilan)


def main():
    print("MobilCuzdan Firebase kimlik kurulumu / gecisi")
    print("Proje:", PROJECT_ID)
    print("Mevcut belgeler silinmeyecek; eski alanlar da korunacak.\n")

    yol = SERVICE_ACCOUNT_PATH.strip().strip('"')
    if not yol:
        yol = "serviceAccountKey.json"
    if not os.path.isfile(yol):
        print("HATA: Dosya bulunamadi:", os.path.abspath(yol))
        input("Cikmak icin Enter...")
        return

    try:
        cred = credentials.Certificate(yol)
        firebase_admin.initialize_app(cred, {"projectId": PROJECT_ID})
        db = firestore.client()

        # 1) Firebase Auth hesaplari: auth = Auth UID. E-posta zorunlu degil.
        print("\n[1/3] Auth kullanicilari taraniyor...")
        auth_users = {}
        page = auth.list_users()
        while page:
            for user in page.users:
                auth_users[user.uid] = user
                data = {"auth": user.uid, "aktif": not user.disabled}
                if user.email:
                    data["email"] = user.email.lower()
                if user.phone_number:
                    data["telefon"] = user.phone_number
                db.collection("kullanicilar").document(user.uid).set(data, merge=True)
            page = page.get_next_page()
        print(f"{len(auth_users)} Auth hesabi kullanici kaydina islendi.")

        # 2) Kartlar: rfid = kart UID, auth = bagli Auth UID (varsa).
        print("\n[2/3] RFID kartlari taraniyor...")
        kartlar = list(db.collection("kartlar").stream())
        kart_sayisi = 0
        for kart in kartlar:
            data = kart.to_dict() or {}
            rfid = data.get("rfid") or data.get("uid") or kart.id
            auth_uid = data.get("auth") or data.get("authUid")
            yeni = {"rfid": str(rfid)}
            if auth_uid:
                yeni["auth"] = str(auth_uid)
                # Auth hesabi mevcutsa kullanici kaydina kart bagini da yaz.
                user_ref = db.collection("kullanicilar").document(str(auth_uid))
                user_ref.set({"auth": str(auth_uid), "rfid": str(rfid)}, merge=True)
            # Eski uid/authUid alanlari silinmez; eski uygulama surumu bozulmasin.
            kart.reference.set(yeni, merge=True)
            kart_sayisi += 1
        print(f"{kart_sayisi} kart belgesi guncellendi.")

        # 3) Eski e-posta anahtarli yetkiler UID anahtarli belgelere kopyalanir.
        print("\n[3/3] Yetkiler UID sistemine aktariliyor...")
        eski_yetkiler = list(db.collection("kasa_yetkileri").stream())
        tasinan = 0
        atlanan = []
        for belge in eski_yetkiler:
            data = belge.to_dict() or {}
            email = (data.get("email") or belge.id).strip().lower()
            if "@" not in email:
                continue
            try:
                user = auth.get_user_by_email(email)
            except Exception:
                atlanan.append(email)
                continue
            rol = data.get("rol", "kullanici")
            yeni = {"auth": user.uid, "email": email, "rol": rol, "aktif": data.get("aktif", True)}
            db.collection("kasa_yetkileri").document(user.uid).set(yeni, merge=True)
            tasinan += 1
        print(f"{tasinan} yetki UID tabanli belgeye kopyalandi.")
        if atlanan:
            print("Auth hesabi bulunamadigi icin atlanan e-postalar:")
            for email in atlanan:
                print(" -", email)

        print("\nTAMAMLANDI.")
        print("Eski kart alanlari ve eski yetki belgeleri silinmedi.")
        print("Yeni duzen: kullanicilar/{authUID} ve kartlar/{rfidUID}.")
        print("RFID-only kartlarda auth alani bulunmayabilir; bu normaldir.")
    except Exception as exc:
        print("\nHATA:", exc)
        print("Service Account dosyasinin dogru projeye ait oldugunu kontrol edin.")
    input("\nKapatmak icin Enter...")


if __name__ == "__main__":
    main()