import random
import string
from datetime import timedelta

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class EmailVerificationToken(models.Model):
    _name = 'email.verification.token'
    _description = 'E-posta Doğrulama Token'
    _rec_name = 'email'

    user_id = fields.Many2one(
        'res.users',
        string='Kullanıcı',
        required=True,
        ondelete='cascade',
    )
    email = fields.Char(string='E-posta', required=True)
    token = fields.Char(string='Doğrulama Kodu', required=True)
    expiry = fields.Datetime(string='Son Geçerlilik Tarihi', required=True)
    is_verified = fields.Boolean(string='Doğrulandı', default=False)
    attempts = fields.Integer(string='Deneme Sayısı', default=0)

    @api.model
    def generate_token_for_user(self, user):
        """Kullanıcı için 6 haneli doğrulama kodu oluşturur ve e-posta gönderir."""
        # Var olan doğrulanmamış tokenları sil
        self.search([('user_id', '=', user.id), ('is_verified', '=', False)]).unlink()

        token_code = ''.join(random.choices(string.digits, k=6))
        expiry = fields.Datetime.now() + timedelta(minutes=15)

        token_record = self.create({
            'user_id': user.id,
            'email': user.email,
            'token': token_code,
            'expiry': expiry,
        })

        token_record._send_verification_email()
        return token_record

    def _send_verification_email(self):
        """Doğrulama kodunu e-posta ile gönderir."""
        self.ensure_one()
        template = self.env.ref(
            'website_email_verification.email_template_verification',
            raise_if_not_found=False,
        )
        if template:
            template.send_mail(self.id, force_send=True)

    @api.model
    def verify_token(self, user_id, token_code):
        """
        Token doğrular.
        Dönüş: 'success' | 'invalid' | 'expired' | 'max_attempts'
        """
        record = self.search([
            ('user_id', '=', user_id),
            ('is_verified', '=', False),
        ], limit=1, order='id desc')

        if not record:
            return 'invalid'

        if record.attempts >= 5:
            return 'max_attempts'

        if fields.Datetime.now() > record.expiry:
            return 'expired'

        record.attempts += 1

        if record.token != token_code:
            return 'invalid'

        record.is_verified = True
        # Kullanıcıyı aktif et
        record.user_id.sudo().write({'active': True})
        return 'success'

    @api.model
    def cleanup_expired_tokens(self):
        """Süresi dolmuş tokenları temizler (cron job için)."""
        expired = self.search([
            ('expiry', '<', fields.Datetime.now()),
            ('is_verified', '=', False),
        ])
        # Süresi dolmuş ve doğrulanmamış kullanıcıları sil
        expired.mapped('user_id').filtered(lambda u: not u.active).sudo().unlink()
        expired.unlink()
