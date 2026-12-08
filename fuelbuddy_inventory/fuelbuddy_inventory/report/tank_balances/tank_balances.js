// Copyright (c) 2026, FuelBuddy and contributors
// For license information, please see license.txt

frappe.query_reports["Tank Balances"] = {
	filters: [
		{
			fieldname: "as_of", label: __("As Of"), fieldtype: "Datetime",
			// Frappe compares doc-less Datetime input with last_value, which drops a clear or re-pick.
			on_make: (control) => { control.get_model_value = () => control.value || ""; },
		},
		{ fieldname: "vehicle_type", label: __("Vehicle Type"), fieldtype: "Select", options: "\nBOWSER\nCONTAINER\nTPT_TANK" },
		{ fieldname: "include_disabled", label: __("Include Disabled"), fieldtype: "Check", default: 0 },
	],
};
