import logging
from odoo import _, api, fields, models, tools
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)

class ContainerPath(models.Model):
    _name = 'container.path'
    _description = "container path"
    _inherit = [
        "mail.thread",
        "mail.activity.mixin",
    ]

    name = fields.Char(string='Name', required=True, translate=True, tracking=True,)
    active = fields.Boolean(
        string="Archived",
        default=True,
        help="If a file is set to archived, it is not displayed, but still exists.",
    )

    desc = fields.Html(string='Description')

    tag_ids = fields.One2many(
        comodel_name="dms.tag",
        inverse_name="container_path_id",
        string='Tags',
        # tracking=True,
    )

    
    @api.constrains('name')
    def _check_unique_symbol(self):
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

    def copy(self, default=None):
        default = dict(default or {})
        default["name"] = _("%s (copy)") % self.name
        return super().copy(default=default)

    def unlink(self):
        for record in self:
            if record.active:
                raise ValidationError(_(f'Cannot delete "{self.env.uid}" "{record.create_uid.name}" active container path.'))
        return super(ContainerPath, self).unlink()