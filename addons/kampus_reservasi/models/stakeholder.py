from odoo import models, fields, api, _


class Stakeholder(models.Model):
    """Register stakeholder (LKM 5.1) - pemetaan kepentingan vs pengaruh."""
    _name = 'kampus.stakeholder'
    _description = 'Register Stakeholder Proyek'
    _inherit = ['mail.thread']
    _order = 'pengaruh desc, name'

    name = fields.Char(string='Stakeholder', required=True, tracking=True)
    kode = fields.Char(string='ID', default='S')
    kategori = fields.Selection([
        ('sponsor', 'Sponsor / Pemilik Proses'),
        ('operasional', 'Pengguna Operasional'),
        ('dosen', 'Dosen / Penguji'),
        ('tim', 'Tim Pengembang'),
        ('lainnya', 'Lainnya'),
    ], string='Kategori', required=True, default='operasional', tracking=True)
    partner_id = fields.Many2one('res.partner', string='Kontak (Contacts)')
    jabatan = fields.Char(string='Jabatan / Peran')
    kepentingan = fields.Text(string='Kepentingan terhadap Proyek', required=True)
    pengaruh = fields.Selection([
        ('T', 'T - Tinggi'),
        ('S', 'S - Sedang'),
        ('R', 'R - Rendah'),
    ], string='Pengaruh', required=True, default='S', tracking=True)
    strategi = fields.Text(string='Strategi Keterlibatan', required=True)
    pic_id = fields.Many2one('res.users', string='PIC Internal', default=lambda self: self.env.user)
    catatan = fields.Text(string='Catatan')

    @api.depends('name', 'kategori')
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"{rec.name} ({dict(self._fields['kategori'].selection).get(rec.kategori, '')})"


class RencanaKomunikasi(models.Model):
    """Rencana komunikasi (LKM 5.2) - informasi, penerima, media, frekuensi, PIC."""
    _name = 'kampus.komunikasi'
    _description = 'Rencana Komunikasi Proyek'
    _order = 'sequence, id'

    sequence = fields.Integer(string='Urutan', default=10)
    informasi = fields.Char(string='Informasi yang Dikomunikasikan', required=True)
    penerima = fields.Char(string='Penerima', required=True)
    media = fields.Char(string='Media / Saluran', required=True)
    frekuensi = fields.Selection([
        ('harian', 'Harian'),
        ('mingguan', 'Mingguan'),
        ('milestone', 'Per Milestone'),
        ('situasional', 'Saat Diperlukan'),
        ('akhir', 'Akhir Proyek'),
    ], string='Frekuensi', required=True, default='mingguan')
    penanggung_jawab_id = fields.Many2one('res.users', string='Penanggung Jawab',
                                          default=lambda self: self.env.user)
    stakeholder_ids = fields.Many2many('kampus.stakeholder', string='Stakeholder Terkait')
    aktif = fields.Boolean(string='Aktif', default=True)
