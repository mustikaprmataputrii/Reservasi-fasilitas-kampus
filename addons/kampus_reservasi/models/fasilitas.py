from odoo import models, fields

class Fasilitas(models.Model):
    _name = 'kampus.fasilitas'
    _description = 'Data Fasilitas Kampus'

    kode = fields.Char(string='Kode Fasilitas', required=True)
    name = fields.Char(string='Nama Fasilitas', required=True)
    jenis_id = fields.Many2one('kampus.jenis.fasilitas', string='Jenis Fasilitas', required=True)
    lokasi = fields.Char(string='Lokasi', required=True)
    kapasitas = fields.Integer(string='Kapasitas', required=True)
    status = fields.Selection([
        ('tersedia', 'Tersedia'),
        ('perawatan', 'Dalam Perawatan')
    ], string='Status', default='tersedia', required=True)