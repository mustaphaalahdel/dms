# Copyright 2020 RGB Consulting
# Copyright 2017-2019 MuK IT GmbH
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

import logging

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class Tag(models.Model):
    _name = "dms.tag"
    _description = "Document Tag"
    _inherit = [
        "mail.thread",
        "mail.activity.mixin",
    ]
    name = fields.Char(
        required=True, 
        translate=True, 
        default="حافظة_",
        tracking=True,
    )

    _parent_store = True
    _parent_name = "parent_id"
    _order = "complete_name asc"
    _rec_name = "complete_name"
    complete_name = fields.Char(
        compute="_compute_complete_name", store=True, recursive=True
    )

    @api.depends("name", "parent_id.complete_name")
    def _compute_complete_name(self):
        for tag in self:
            if tag.parent_id:
                tag.complete_name = f"{tag.parent_id.complete_name} / {tag.name}"
            else:
                tag.complete_name = tag.name

    
    parent_id = fields.Many2one(
        string="Parent Tag",
        comodel_name="dms.tag",
        ondelete="cascade",
        index="btree",
        tracking=True,
    )
    @api.constrains("parent_id")
    def _check_category_recursion(self):
        if not self._check_recursion():
            raise ValidationError(_("Error! You cannot create recursive tags."))
        return True
    child_tag_ids = fields.One2many(
        string="Child Tags",
        comodel_name="dms.tag",
        inverse_name="parent_id",
    )
    parent_path = fields.Char(index="btree", unaccent=False)
    count_tags = fields.Integer(
        string="Count Subtags", compute="_compute_count_tags",
    )
    @api.depends("child_tag_ids")
    def _compute_count_tags(self):
        for record in self:
            record.count_tags = len(record.child_tag_ids)


    container_path_id = fields.Many2one(
        required=True,
        comodel_name="container.path",
        string="Container Path",
        tracking=True,
        ondelete="cascade",
    )

    active = fields.Boolean(
        default=True,
        help="The active field allows you " "to hide the tag without removing it.",
    )
    category_id = fields.Many2one(
        comodel_name="dms.category",
        context={"dms_category_show_path": True},
        string="Category",
        ondelete="set null",
    )
    color = fields.Integer(string="Color Index", default=10)
    directory_ids = fields.Many2many(
        comodel_name="dms.directory",
        relation="dms_directory_tag_rel",
        column1="tid",
        column2="did",
        string="Directories",
        readonly=True,
        copy=False
    )


    file_ids = fields.Many2many(
        comodel_name="dms.file",
        relation="dms_file_tag_rel",
        column1="tid",
        column2="fid",
        string="Files",
        readonly=True,
        copy=False
    )
    count_directories = fields.Integer(compute="_compute_count_directories")
    count_files = fields.Integer(compute="_compute_count_files")

    desc = fields.Html(string="Description")

    # _sql_constraints = [
    #     ("name_uniq", "unique (name, category_id)", "Tag name already exists!"),
    # ]

    # _sql_constraints = [
    #     ('dms_tag_name_unique', 
    #     'unique(name)',
    #     'The value {tag_name} already exists!'
    #     )
    # ]

    @api.constrains('name')
    def _check_unique_name(self):
        for record in self:
            existing_tag = self.search([('parent_id', '=', record.parent_id.id), ('name', '=', record.name), ('id', '!=', record.id)])
            if existing_tag:
                raise ValidationError(
                    _(
                        "The value {field_name} already exists"
                    ).format(
                        field_name=record.complete_name,
                    )
                )

    @api.depends("directory_ids")
    def _compute_count_directories(self):
        for rec in self:
            rec.count_directories = len(rec.directory_ids)

    @api.depends("file_ids")
    def _compute_count_files(self):
        for rec in self:
            rec.count_files = len(rec.file_ids)

    def copy(self, default=None):
        default = dict(default or {})
        default["name"] = _("%s (copy)") % self.name
        return super().copy(default=default)
