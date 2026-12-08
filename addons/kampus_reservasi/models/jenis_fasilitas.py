from odoo import models, fields

class JenisFasilitas(models.Model):
    _name = 'kampus.jenis.fasilitas'
    _description = 'Jenis Fasilitas Kampus'

    name = fields.Char(string='Nama Jenis', required=True)
    fasilitas_ids = fields.One2many('kampus.fasilitas', 'jenis_id', string='Daftar Fasilitas')