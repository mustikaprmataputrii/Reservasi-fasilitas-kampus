from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class Risiko(models.Model):
    """Register risiko (LKM 6.1) - P x I, respons, PIC."""
    _name = 'kampus.risiko'
    _description = 'Register Risiko Proyek'
    _inherit = ['mail.thread']
    _order = 'skor desc, id'

    name = fields.Char(string='Risiko', required=True, tracking=True)
    kode = fields.Char(string='Kode', default='RSK')
    kategori = fields.Selection([
        ('teknis', 'Teknis'),
        ('scope', 'Scope / Kebutuhan'),
        ('sumber_daya', 'Sumber Daya'),
        ('data', 'Data / Migrasi'),
        ('eksternal', 'Eksternal'),
    ], string='Kategori', required=True, default='teknis', tracking=True)
    p = fields.Integer(string='Probabilitas (P)', required=True, default=3, tracking=True)
    i = fields.Integer(string='Dampak (I)', required=True, default=3, tracking=True)
    skor = fields.Integer(string='Skor P x I', compute='_compute_skor', store=True)
    level = fields.Selection([
        ('rendah', 'Rendah'),
        ('sedang', 'Sedang'),
        ('tinggi', 'Tinggi'),
        ('kritis', 'Kritis'),
    ], string='Level Risiko', compute='_compute_skor', store=True)
    respons = fields.Text(string='Respons / Mitigasi', required=True)
    pic_id = fields.Many2one('res.users', string='PIC', default=lambda self: self.env.user, tracking=True)
    status = fields.Selection([
        ('terbuka', 'Terbuka'),
        ('dimonitor', 'Dimonitor'),
        ('tertutup', 'Tertutup'),
    ], string='Status', default='terbuka', tracking=True)
    task_id = fields.Many2one('project.task', string='Terkait Task WBS')
    tanggal_review = fields.Date(string='Tanggal Review Terakhir')

    @api.depends('p', 'i')
    def _compute_skor(self):
        for rec in self:
            rec.skor = (rec.p or 0) * (rec.i or 0)
            s = rec.skor
            if s >= 16:
                rec.level = 'kritis'
            elif s >= 10:
                rec.level = 'tinggi'
            elif s >= 5:
                rec.level = 'sedang'
            else:
                rec.level = 'rendah'

    @api.constrains('p', 'i')
    def _check_skala(self):
        for rec in self:
            if not (1 <= rec.p <= 5) or not (1 <= rec.i <= 5):
                raise ValidationError(_("Probabilitas dan Dampak harus berada pada skala 1 sampai 5."))


class KasusUji(models.Model):
    """Kasus pengujian & penerimaan (LKM 6.2) - TC-01..TC-05."""
    _name = 'kampus.kasus.uji'
    _description = 'Kasus Pengujian dan Penerimaan'
    _inherit = ['mail.thread']
    _order = 'kode, id'

    kode = fields.Char(string='Test ID', required=True, default='TC-')
    skenario = fields.Char(string='Skenario', required=True)
    hasil_diharapkan = fields.Text(string='Hasil Diharapkan', required=True)
    hasil_aktual = fields.Text(string='Hasil Aktual')
    status = fields.Selection([
        ('pass', 'Pass'),
        ('fail', 'Fail'),
        ('belum', 'Belum Diuji'),
    ], string='Status', default='belum', tracking=True)
    penguji_id = fields.Many2one('res.users', string='Penguji', default=lambda self: self.env.user)
    tanggal_uji = fields.Date(string='Tanggal Uji')
    requirement = fields.Char(string='Terkait FR / WP')
    bukti = fields.Text(string='Bukti (screenshot / log / commit)')


class LogPerubahan(models.Model):
    """Log perubahan dan isu (LKM 6.3)."""
    _name = 'kampus.log.perubahan'
    _description = 'Log Perubahan dan Isu Proyek'
    _inherit = ['mail.thread']
    _order = 'tanggal desc, id desc'

    tanggal = fields.Date(string='Tanggal', required=True, default=fields.Date.context_today)
    tipe = fields.Selection([
        ('perubahan', 'Permintaan Perubahan'),
        ('isu', 'Isu / Gangguan'),
        ('bug', 'Bug'),
    ], string='Tipe', required=True, default='isu', tracking=True)
    judul = fields.Char(string='Isu / Permintaan Perubahan', required=True, tracking=True)
    dampak = fields.Text(string='Dampak Scope - Waktu - Biaya', required=True)
    keputusan = fields.Text(string='Keputusan / Tindakan', required=True)
    pic_id = fields.Many2one('res.users', string='PIC', default=lambda self: self.env.user, tracking=True)
    status = fields.Selection([
        ('terbuka', 'Terbuka'),
        ('proses', 'Dalam Proses'),
        ('selesai', 'Selesai'),
    ], string='Status', default='terbuka', tracking=True)
    task_id = fields.Many2one('project.task', string='Terkait Task WBS')
