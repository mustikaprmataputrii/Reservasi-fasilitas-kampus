from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class KampusReservasi(models.Model):
    _name = 'kampus.reservasi'
    _description = 'Data Reservasi Fasilitas Kampus'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Kode Reservasi', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    nama_kegiatan = fields.Char(string='Nama Kegiatan', required=True, tracking=True)
    pemohon_id = fields.Many2one('res.users', string='Pemohon', default=lambda self: self.env.user, tracking=True)
    email_pemohon = fields.Char(string='Email Pemohon', tracking=True)
    fasilitas_id = fields.Many2one('kampus.fasilitas', string='Fasilitas', required=True, tracking=True)
    tanggal = fields.Date(string='Tanggal Kegiatan', required=True, tracking=True)
    jam_mulai = fields.Float(string='Jam Mulai', required=True, tracking=True)
    jam_selesai = fields.Float(string='Jam Selesai', required=True, tracking=True)
    jumlah_peserta = fields.Integer(string='Jumlah Peserta', required=True)
    kebutuhan_khusus = fields.Text(string='Kebutuhan Khusus')
    status = fields.Selection([
        ('menunggu', 'Menunggu Persetujuan'),
        ('disetujui', 'Disetujui'),
        ('ditolak', 'Ditolak')
    ], string='Status', default='menunggu', tracking=True)
    alasan_penolakan = fields.Text(string='Alasan Penolakan', tracking=True)

    # Relasi ke log persetujuan (jejak audit keputusan admin)
    log_ids = fields.One2many('kampus.log.persetujuan', 'reservasi_id', string='Log Persetujuan', groups='kampus_reservasi.group_reservasi_admin')
    log_count = fields.Integer(string='Jumlah Log', compute='_compute_log_count')

    @api.depends('log_ids')
    def _compute_log_count(self):
        for rec in self:
            # sudo(): mahasiswa tidak punya hak baca log persetujuan
            rec.log_count = self.env['kampus.log.persetujuan'].sudo().search_count([('reservasi_id', '=', rec.id)])

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                # sudo(): mahasiswa pemohon tidak punya hak baca ir.sequence
                vals['name'] = self.env['ir.sequence'].sudo().next_by_code('kampus.reservasi') or _('New')
        return super(KampusReservasi, self).create(vals_list)

    @api.constrains('jam_mulai', 'jam_selesai')
    def _check_jam(self):
        for rec in self:
            if rec.jam_selesai <= rec.jam_mulai:
                raise ValidationError(_("Jam selesai harus lebih besar dari jam mulai."))

    @api.constrains('jumlah_peserta')
    def _check_jumlah_peserta(self):
        for rec in self:
            if rec.jumlah_peserta <= 0:
                raise ValidationError(_("Jumlah peserta harus lebih besar dari 0."))

    @api.constrains('fasilitas_id', 'tanggal', 'jam_mulai', 'jam_selesai', 'status')
    def _check_bentrok_jadwal(self):
        for rec in self:
            if rec.status == 'ditolak':
                continue
            bentrok = self.search([
                ('id', '!=', rec.id),
                ('fasilitas_id', '=', rec.fasilitas_id.id),
                ('tanggal', '=', rec.tanggal),
                ('status', '=', 'disetujui'),
                ('jam_mulai', '<', rec.jam_selesai),
                ('jam_selesai', '>', rec.jam_mulai)
            ])
            if bentrok:
                raise ValidationError(_("Jadwal bentrok! Fasilitas '%s' sudah disetujui untuk kegiatan lain pada jam tersebut.") % rec.fasilitas_id.name)

    def _catat_log(self, keputusan, alasan=False):
        """Mencatat setiap keputusan admin ke tabel log persetujuan (jejak audit)."""
        Log = self.env['kampus.log.persetujuan']
        for rec in self:
            Log.create({
                'reservasi_id': rec.id,
                'admin_id': self.env.user.id,
                'keputusan': keputusan,
                'alasan': alasan or False,
            })

    def action_approve(self):
        for rec in self:
            rec.status = 'disetujui'
            rec._catat_log('disetujui')
            rec.message_post(body=_("Pengajuan reservasi Anda untuk kegiatan '%s' telah **DISETUJUI** oleh Admin Sarpras.") % rec.nama_kegiatan)

    def action_reject(self):
        for rec in self:
            if not rec.alasan_penolakan:
                raise ValidationError(_("Mohon isi Alasan Penolakan sebelum menolak pengajuan."))
            rec.status = 'ditolak'
            rec._catat_log('ditolak', rec.alasan_penolakan)
            rec.message_post(body=_("Pengajuan reservasi Anda untuk kegiatan '%s' telah **DITOLAK**. Alasan: %s") % (rec.nama_kegiatan, rec.alasan_penolakan))
