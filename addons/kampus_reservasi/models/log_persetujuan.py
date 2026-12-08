from odoo import models, fields

class LogPersetujuan(models.Model):
    _name = 'kampus.log.persetujuan'
    _description = 'Log Persetujuan'

    reservasi_id = fields.Many2one('kampus.reservasi', string='Reservasi', required=True)
    admin_id = fields.Many2one('res.users', string='Admin', required=True)
    keputusan = fields.Selection([('disetujui', 'Disetujui'), ('ditolak', 'Ditolak')], required=True)
    alasan = fields.Text(string='Alasan')