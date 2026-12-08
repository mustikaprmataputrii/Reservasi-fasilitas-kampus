from odoo import http, Command, _
from odoo.http import request
from odoo.addons.web.controllers.home import Home

# Daftar akun yang boleh masuk backend Odoo (tulis persis seperti kolom Login di Settings > Users)
ADMIN_LOGINS = {
    'puput01707@gmail.com',
    'agnigaluhessavandriya@gmail.com',
}
EMAIL_DOMAIN_MAHASISWA = '@student.uin-malang.ac.id'


def is_admin_user(user):
    """Hanya akun administrator ini yang boleh masuk backend Odoo."""
    return bool(user) and (user.login or '').strip().lower() in ADMIN_LOGINS


# 1. Override Controller Login & Akses Backend Odoo
class CustomAuthSignup(Home):

    # Setelah login berhasil: admin -> /web, selain itu -> /reservasi
    def _login_redirect(self, uid, redirect=None):
        user = request.env['res.users'].sudo().browse(uid)
        if is_admin_user(user):
            return redirect or '/web'
        return '/reservasi'

    # Blokir akses langsung ke backend (/web) bagi non-admin
    @http.route()
    def web_client(self, s_action=None, **kw):
        if request.session.uid:
            user = request.env['res.users'].sudo().browse(request.session.uid)
            if not is_admin_user(user):
                return request.redirect('/reservasi')
        return super().web_client(s_action, **kw)


# 2. Controller Utama Modul Reservasi Kampus
class ReservasiWebsite(http.Controller):

    # A. Registrasi Mahasiswa (otomatis Portal User, bukan Internal User)
    @http.route('/reservasi/register', type='http', auth='public', website=True, csrf=False)
    def register_mahasiswa(self, **post):
        error_msg = None
        success_msg = None

        if request.httprequest.method == 'POST':
            name = post.get('name', '').strip()
            email = post.get('login', '').strip().lower()
            password = post.get('password', '').strip()

            if not email.endswith(EMAIL_DOMAIN_MAHASISWA):
                error_msg = "Pendaftaran ditolak! Anda wajib menggunakan email resmi mahasiswa (@student.uin-malang.ac.id)."
            elif not password:
                error_msg = "Password tidak boleh kosong!"
            else:
                existing_user = request.env['res.users'].sudo().search([('login', '=', email)])
                if existing_user:
                    error_msg = "Email ini sudah terdaftar! Silakan langsung login."
                else:
                    try:
                        portal_group = request.env.ref('base.group_portal')
                        new_user = request.env['res.users'].sudo().with_context(
                            no_reset_password=True
                        ).create({
                            'name': name,
                            'login': email,
                            'email': email,
                            'active': True,
                            'group_ids': [Command.set([portal_group.id])],  # Portal saja (Odoo 19)
                        })
                        new_user.sudo().write({'password': password})
                        success_msg = "Pendaftaran berhasil! Silakan login menggunakan akun Anda."
                    except Exception as ex:
                        error_msg = f"Gagal mendaftar: {str(ex)}"

        return request.render('kampus_reservasi.template_register_mahasiswa', {
            'error_msg': error_msg,
            'success_msg': success_msg,
        })

    # B. Redirect Halaman Utama (/)
    @http.route('/', type='http', auth='public', website=True)
    def index_redirect(self, **kw):
        if request.session.uid:
            if is_admin_user(request.env.user):
                return request.redirect('/web')
            return request.redirect('/reservasi')
        return request.redirect('/web/login')

    # C. Dashboard Reservasi
    @http.route('/reservasi', type='http', auth='user', website=True)
    def dashboard_reservasi(self, **kw):
        fasilitas_obj = request.env['kampus.fasilitas'].sudo()
        reservasi_obj = request.env['kampus.reservasi'].sudo()

        fasilitas_list = fasilitas_obj.search([('status', '=', 'tersedia')])
        total_fasilitas = fasilitas_obj.search_count([])
        total_reservasi = reservasi_obj.search_count([('status', '=', 'disetujui')])

        return request.render('kampus_reservasi.template_dashboard_reservasi', {
            'fasilitas_list': fasilitas_list,
            'total_fasilitas': total_fasilitas,
            'total_reservasi': total_reservasi,
        })

    # D. Form Pengajuan Reservasi
    @http.route('/reservasi/form', type='http', auth='user', website=True)
    def form_reservasi(self, **kw):
        user = request.env.user
        user_email = (user.email or '').strip().lower()

        if not user_email.endswith(EMAIL_DOMAIN_MAHASISWA) and not is_admin_user(user):
            return request.render('kampus_reservasi.template_akses_ditolak', {
                'msg': f'Akses ditolak! Akun ({user_email}) bukan email resmi mahasiswa UIN Malang (@student.uin-malang.ac.id).'
            })

        fasilitas_list = request.env['kampus.fasilitas'].sudo().search([('status', '=', 'tersedia')])
        return request.render('kampus_reservasi.template_form_reservasi', {
            'fasilitas_list': fasilitas_list,
            'user_email': user_email
        })

    # E. Submit Form Reservasi
    @http.route('/reservasi/submit', type='http', auth='user', methods=['POST'], website=True, csrf=False)
    def submit_reservasi(self, **post):
        user = request.env.user
        user_email = (user.email or '').strip().lower()

        if not user_email.endswith(EMAIL_DOMAIN_MAHASISWA) and not is_admin_user(user):
            fasilitas_list = request.env['kampus.fasilitas'].sudo().search([('status', '=', 'tersedia')])
            return request.render('kampus_reservasi.template_form_reservasi', {
                'fasilitas_list': fasilitas_list,
                'error_msg': 'Pengajuan ditolak! Email wajib berakhiran @student.uin-malang.ac.id.',
                'user_email': user_email
            })

        request.env['kampus.reservasi'].sudo().create({
            'nama_kegiatan': post.get('nama_kegiatan'),
            'pemohon_id': user.id,
            'email_pemohon': user_email,
            'fasilitas_id': int(post.get('fasilitas_id')),
            'tanggal': post.get('tanggal'),
            'jam_mulai': float(post.get('jam_mulai')),
            'jam_selesai': float(post.get('jam_selesai')),
            'jumlah_peserta': int(post.get('jumlah_peserta')),
            'kebutuhan_khusus': post.get('kebutuhan_khusus'),
        })
        return request.render('kampus_reservasi.template_sukses_reservasi')

    # F. Riwayat Reservasi Mahasiswa
    @http.route('/reservasi/riwayat', type='http', auth='user', website=True)
    def riwayat_reservasi(self, **kw):
        my_reservations = request.env['kampus.reservasi'].sudo().search([
            ('pemohon_id', '=', request.env.user.id)
        ], order='create_date desc')

        return request.render('kampus_reservasi.template_riwayat_reservasi', {
            'reservasi_list': my_reservations
        })