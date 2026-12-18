# Copyright (c) 2026, FuelBuddy and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint


class FuelInventorySettings(Document):
	def validate(self):
		if self.fuel_warehouse and cint(frappe.db.get_value("Warehouse", self.fuel_warehouse, "is_group")):
			frappe.throw("The fuel warehouse must be a warehouse, not a group.")
		if self.fuel_item and not cint(frappe.db.get_value("Item", self.fuel_item, "is_stock_item")):
			frappe.throw("The fuel item must be a stock item.")
		if self.difference_account:
			self.validate_difference_account()

	def validate_difference_account(self):
		account = frappe.db.get_value(
			"Account",
			self.difference_account,
			["is_group", "disabled", "account_type", "company"],
			as_dict=True,
		)
		if not account:
			frappe.throw(f"Account {self.difference_account} does not exist.")
		if cint(account.is_group):
			frappe.throw("The difference account must be a ledger account, not a group.")
		if cint(account.disabled):
			frappe.throw(f"The difference account {self.difference_account} is disabled.")
		if account.account_type == "Stock":
			frappe.throw(
				"The difference account cannot be a Stock type account: ERPNext refuses it on a Stock Entry."
			)
		company = self.fuel_warehouse and frappe.db.get_value("Warehouse", self.fuel_warehouse, "company")
		if company and account.company != company:
			frappe.throw(
				f"The difference account belongs to {account.company}, but the fuel warehouse to {company}."
			)
