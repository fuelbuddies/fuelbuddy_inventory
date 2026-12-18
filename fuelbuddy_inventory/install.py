"""Install, migrate and uninstall steps. All are idempotent.

``after_install`` and ``after_migrate`` both create the custom fields (a patch would not do on a
new install: ``bench install-app`` marks a new app's patches as applied without running them).
"""

import frappe

from fuelbuddy_inventory import custom_fields, flags

TLE = "Tank Ledger Entry"
# IDEV-3685: erp-functions posts a GRN's meter difference under these types (name -> purpose).
STOCK_ENTRY_TYPES = {"Receipt Gain": "Material Receipt", "Receipt Loss": "Material Issue"}


def after_install():
	_setup()


def after_migrate():
	_setup()


def _setup():
	custom_fields.ensure_all()
	flags.ensure_issue_type()
	ensure_stock_entry_types()


def ensure_stock_entry_types():
	for name, purpose in STOCK_ENTRY_TYPES.items():
		current = frappe.db.get_value("Stock Entry Type", name, "purpose")
		if current is None:
			doc = frappe.new_doc("Stock Entry Type")
			doc.name = name  # autoname Prompt keeps it
			doc.purpose = purpose  # the doctype default is Material Issue, and the field is set_only_once
			doc.insert()
		elif current != purpose:
			frappe.throw(
				f"Stock Entry Type {name} has purpose {current}, not {purpose}: a GRN's meter difference would post "
				"the wrong way. Its purpose cannot be edited in the form: delete the type, or correct its purpose "
				"from the System Console, then migrate again.",
				title="Stock Entry Type mismatch",
			)


def before_uninstall():
	"""Refuse while the tank ledger holds rows: uninstalling would drop the only record of where the
	fuel sits, and the custom fields every posted document names a tank in."""
	if frappe.db.table_exists(TLE) and frappe.db.count(TLE):
		frappe.throw(
			f"fuelbuddy_inventory cannot be uninstalled: {TLE} holds {frappe.db.count(TLE)} rows. "
			"The tank ledger is the record of where the fuel sits.",
			title="Uninstall refused",
		)
