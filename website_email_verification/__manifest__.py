{
    'name': 'Website Email Verification',
    'version': '18.0.1.0.0',
    'summary': 'Kullanıcı kaydında e-posta doğrulama kodu gönderir',
    'description': """
        Website üzerinden kayıt olan kullanıcılara e-posta doğrulama kodu gönderir.
        Kullanıcı kodu girerek e-postasını doğrulayana kadar hesabı aktif olmaz.
    """,
    'author': 'EmreYilmaz-16',
    'category': 'Website',
    'depends': ['website', 'auth_signup', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/mail_template.xml',
        'views/verification_page.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
