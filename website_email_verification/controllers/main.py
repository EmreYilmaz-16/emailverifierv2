import logging
import werkzeug

from odoo import http, _
from odoo.http import request
from odoo.addons.auth_signup.controllers.main import AuthSignupHome

_logger = logging.getLogger(__name__)


class EmailVerificationController(AuthSignupHome):

    @http.route('/web/signup', type='http', auth='public', website=True, sitemap=False)
    def web_auth_signup(self, *args, **kw):
        """
        Kayıt formunu override eder.
        Başarılı kayıt sonrası kullanıcıyı doğrulama sayfasına yönlendirir.
        """
        qcontext = self.get_auth_signup_qcontext()

        if not qcontext.get('token') and not qcontext.get('signup_enabled'):
            raise werkzeug.exceptions.NotFound()

        if 'error' not in qcontext and request.httprequest.method == 'POST':
            try:
                self.do_signup(qcontext)
                # Kaydı başarılı: kullanıcıyı bul ve pasif yap, token gönder
                login = qcontext.get('login')
                user = request.env['res.users'].sudo().search(
                    [('login', '=', login)], limit=1
                )
                if user:
                    user.sudo().write({'active': False})
                    request.env['email.verification.token'].sudo().generate_token_for_user(user)
                    # Session'a user_id kaydet (doğrulama için)
                    request.session['pending_verification_user_id'] = user.id
                    return request.redirect('/verify-email')
            except Exception as e:
                qcontext['error'] = str(e)
                _logger.exception("Kayıt sırasında hata oluştu")

        response = super().web_auth_signup(*args, **kw)
        return response

    @http.route('/verify-email', type='http', auth='public', website=True, sitemap=False)
    def verify_email_page(self, **kw):
        """E-posta doğrulama sayfasını gösterir."""
        user_id = request.session.get('pending_verification_user_id')
        if not user_id:
            return request.redirect('/web/login')

        values = {
            'error': kw.get('error'),
            'success': kw.get('success'),
        }
        return request.render('website_email_verification.verification_page', values)

    @http.route('/verify-email/submit', type='http', auth='public', website=True,
                methods=['POST'], sitemap=False, csrf=True)
    def verify_email_submit(self, token_code='', **kw):
        """Doğrulama kodunu kontrol eder."""
        user_id = request.session.get('pending_verification_user_id')
        if not user_id:
            return request.redirect('/web/login')

        token_code = token_code.strip()
        result = request.env['email.verification.token'].sudo().verify_token(
            user_id, token_code
        )

        if result == 'success':
            del request.session['pending_verification_user_id']
            user = request.env['res.users'].sudo().browse(user_id)
            # Kullanıcıyı otomatik giriş yaptır
            request.session.authenticate(
                request.env.cr.dbname, user.login, None
            )
            return request.redirect('/?verified=1')

        error_messages = {
            'invalid': _('Girdiğiniz kod hatalı. Lütfen tekrar deneyin.'),
            'expired': _('Doğrulama kodunun süresi dolmuş. Lütfen yeni kod talep edin.'),
            'max_attempts': _('Çok fazla hatalı deneme. Lütfen yeni kod talep edin.'),
        }
        return request.redirect(
            '/verify-email?error=' + error_messages.get(result, _('Bir hata oluştu.'))
        )

    @http.route('/verify-email/resend', type='http', auth='public', website=True,
                methods=['POST'], sitemap=False, csrf=True)
    def verify_email_resend(self, **kw):
        """Doğrulama kodunu yeniden gönderir."""
        user_id = request.session.get('pending_verification_user_id')
        if not user_id:
            return request.redirect('/web/login')

        user = request.env['res.users'].sudo().browse(user_id)
        if user.exists():
            request.env['email.verification.token'].sudo().generate_token_for_user(user)

        return request.redirect(
            '/verify-email?success=' + _('Yeni doğrulama kodu e-posta adresinize gönderildi.')
        )
