"""Install, migrate and uninstall steps. All are idempotent.

``after_install`` and ``after_migrate`` both create the custom fields (a patch would not do on a
new install: ``bench install-app`` marks a new app's patches as applied without running them).
"""

import frappe

from fuelbuddy_inventory import custom_fields, flags

TLE = "Tank Ledger Entry"


def after_install():
	_setup()


def after_migrate():
	_setup()


def _setup():
	custom_fields.ensure_all()
	flags.ensure_issue_type()


def before_uninstall():
	"""Refuse while the tank ledger holds rows: uninstalling would drop the only record of where the
	fuel sits, and the custom fields every posted document names a tank in."""
	if frappe.db.table_exists(TLE) and frappe.db.count(TLE):
		frappe.throw(
			f"fuelbuddy_inventory cannot be uninstalled: {TLE} holds {frappe.db.count(TLE)} rows. "
			"The tank ledger is the record of where the fuel sits.",
			title="Uninstall refused",
		)
