# website_email_verification

Odoo 18 için website kullanıcı kaydında e-posta doğrulama addon'u.

## Özellikler

- Kayıt olan kullanıcıya otomatik **6 haneli doğrulama kodu** gönderir
- Kod **15 dakika** geçerlidir
- Maksimum **5 hatalı deneme** hakkı
- Süresi dolan kodlar için **yeni kod talep** özelliği
- Doğrulanmamış hesaplar **pasif** tutulur
- Başarılı doğrulama sonrası kullanıcı **otomatik giriş** yapar

## Kurulum

1. Bu klasörü Odoo `addons` dizinine kopyalayın:
   ```bash
   cp -r website_email_verification /path/to/odoo/addons/
   ```

2. Odoo'yu yeniden başlatın ve modülü güncelleyin:
   ```bash
   ./odoo-bin -u website_email_verification -d your_database
   ```

3. **Ayarlar → Uygulamalar** menüsünden `Website Email Verification` modülünü yükleyin.

4. **Ayarlar → Teknik → E-posta → Giden Mail Sunucusu** menüsünden SMTP ayarlarınızı yapılandırın.

## Gereksinimler

- Odoo 18
- `website` modülü
- `auth_signup` modülü
- `mail` modülü

## Kullanıcı Akışı

```
Kullanıcı Kayıt Formu
        ↓
Hesap oluşturulur (pasif)
        ↓
6 haneli kod e-posta ile gönderilir
        ↓
/verify-email sayfasına yönlendirilir
        ↓
Kullanıcı kodu girer
        ↓
✅ Doğru → Hesap aktifleşir, otomatik giriş
❌ Yanlış → Hata mesajı (max 5 deneme)
⏰ Süresi dolmuş → Yeni kod talep et
```

## Lisans

LGPL-3
