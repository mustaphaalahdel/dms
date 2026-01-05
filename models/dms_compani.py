import logging
from odoo import _, api, fields, models, tools
from odoo.exceptions import UserError, ValidationError
import base64
import qrcode
from io import BytesIO

_logger = logging.getLogger(__name__)

class DMSCompani(models.Model):
    _name = 'dms.compani'
    _description = "compani"
    _inherit = [
        "mail.thread",
        "dms.mixins.thumbnail",
        "mail.activity.mixin",
    ]

    symbol = fields.Char(string="Symbol", required=False, tracking=True)
    qr_code = fields.Binary(string="QRCode", compute='generate_qr_code')
    def generate_qr_code(self):
        for rec in self:
            if qrcode and base64:
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                    box_size=3,
                    border=4,
                )
                qr.add_data(rec.symbol)
                qr.make(fit=True)
                img = qr.make_image()
                temp = BytesIO()
                img.save(temp, format="PNG")
                qr_image = base64.b64encode(temp.getvalue())
                rec.update({'qr_code': qr_image})


    name = fields.Char(string='Name', required=True, translate=True, tracking=True,)
    active = fields.Boolean(
        string="Archived",
        default=True,
        help="If a file is set to archived, it is not displayed, but still exists.",
    )
    founding_date = fields.Date(string="Founding Date", tracking=True, required=True)
    expire_date = fields.Date(string="Expire Date", tracking=True,)

    compani_state = fields.Selection(
        compute="_compute_compani_state",
        string="Compani State",
        selection=[
            ("1", "Effective"),
            ("0", "Finished"),
        ],
    )

    @api.depends('expire_date')
    def _compute_compani_state(self):
        print("depends _compute_compani_state")
        for record in self:
            if record.expire_date == False:
                record.compani_state = "1"
            elif record.expire_date <= fields.Date.today():
                record.compani_state = "0"
            else:
                record.compani_state = "1"

    desc = fields.Html(string='Description')

    directory_ids = fields.One2many(
        comodel_name="dms.directory",
        inverse_name="compani_id",
        string='Directories',
        # tracking=True,
    )

    
    @api.constrains('name')
    def _check_unique_name(self):
        for record in self:
            existing_tag = self.search([('name', '=', record.name), ('id', '!=', record.id)])
            if existing_tag:
                raise ValidationError(
                    _(
                        "The value {field_name} already exists"
                    ).format(
                        field_name=record.name,
                    )
                )
    @api.constrains('symbol')
    def _check_unique_symbol(self):
        for record in self:
            if record.symbol != False and record.symbol != None and record.symbol != '':
                existing_tag = self.search(['&', ('symbol', '=', record.symbol), ('id', '!=', record.id)])
                if existing_tag:
                    raise ValidationError(
                        _(
                            "The symbol value {field_symbol} already exists"
                        ).format(
                            field_symbol=record.symbol,
                        )
                    )


    def copy(self, default=None):
        default = dict(default or {})
        default["symbol"] = False
        default["name"] = _("%s (copy)") % self.name
        return super().copy(default=default)

    def unlink(self):
        for record in self:
            if record.active:
                raise ValidationError(_(f'Cannot delete "{self.env.uid}" "{record.create_uid.name}" active compani.'))
        return super(DMSCompani, self).unlink()
