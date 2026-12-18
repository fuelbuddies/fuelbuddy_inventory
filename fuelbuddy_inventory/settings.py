"""Fuel Inventory Settings, and the posting-time helpers every hook shares."""

import datetime

import frappe
from frappe.utils import flt, get_datetime, get_time, getdate

SETTINGS = "Fuel Inventory Settings"


def get_settings():
	"""{fuel_item, fuel_warehouse, tracking_start (datetime), approval_threshold_litres,
	difference_account}.

	Until the fuel item, the fuel warehouse and tracking start are all set, the app is inert: nothing
	is checked and nothing is written. difference_account does not depend on them."""
	doc = frappe.get_cached_doc(SETTINGS)
	tracking_start = doc.get("tracking_start")
	return frappe._dict(
		fuel_item=doc.get("fuel_item") or None,
		fuel_warehouse=doc.get("fuel_warehouse") or None,
		# get_datetime(None) returns now, not None.
		tracking_start=get_datetime(tracking_start) if tracking_start else None,
		approval_threshold_litres=flt(doc.get("approval_threshold_litres")),
		difference_account=doc.get("difference_account") or None,
	)


def is_configured(settings=None):
	settings = settings or get_settings()
	return bool(settings.fuel_item and settings.fuel_warehouse and settings.tracking_start)


def to_time(value):
	"""A Time field's value (str, timedelta or time) as a datetime.time."""
	if isinstance(value, datetime.timedelta):
		return (datetime.datetime.min + value).time()
	if isinstance(value, datetime.time):
		return value
	return get_time(value or "00:00:00")


def posting_datetime(posting_date, posting_time):
	return datetime.datetime.combine(getdate(posting_date), to_time(posting_time))


def doc_posting_datetime(doc):
	return posting_datetime(doc.posting_date, doc.get("posting_time"))


def is_tracked(doc, settings=None):
	"""True when the app is configured and `doc` is dated on or after tracking start.

	Documents dated before tracking start need no tank and write no tank rows."""
	settings = settings or get_settings()
	if not is_configured(settings) or not doc.get("posting_date"):
		return False
	return doc_posting_datetime(doc) >= settings.tracking_start
