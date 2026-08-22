"""Builds the app's Workspace tree programmatically instead of via a
fixture. Mirrors the pattern already proven to work in this exact
environment (see ca_firm/setup/workspace.py) - a fixture-based Workspace
was found to be silently removed by bench migrate's orphan-workspace
cleanup on this Frappe version (v16.31.0), while a parent+children
structure rebuilt on every install/migrate, with an explicit
"Workspace Sidebar" cache cleanup afterward, survives.

Rebuilt (delete then recreate) on every install/migrate so it always
matches the app's current doctype/report list - deleting the parent
alone doesn't cascade to children in Frappe, so every workspace this app
owns is dropped and recreated together each time.
"""

import json

import frappe

TOP_WORKSPACE = "Pakistan Income Tax"

# (workspace_name, module, [(section_header, [(label, link_to[, link_type]), ...]), ...])
# link_type defaults to "DocType"; pass "Report" for a report shortcut.
CHILD_WORKSPACES = [
	("Client Management", "Tax Client Management", [
		("Clients", [
			("Taxpayer", "Taxpayer"),
			("Industry Sector", "Industry Sector"),
		]),
		("Intake & Engagement", [
			("Taxpayer Questionnaire Template", "Taxpayer Questionnaire Template"),
			("Taxpayer Questionnaire Response", "Taxpayer Questionnaire Response"),
			("Engagement", "Engagement"),
		]),
	]),
	("Tax Law Library", "Tax Law Library", [
		("Sections & Provisions", [
			("Income Tax Section", "Income Tax Section"),
			("Section Provision Version", "Section Provision Version"),
			("Law Chapter", "Law Chapter"),
		]),
		("Instruments", [
			("Tax Year", "Tax Year"),
			("Finance Act", "Finance Act"),
			("SRO", "SRO"),
			("Circular", "Circular"),
			("Case Law Reference", "Case Law Reference"),
		]),
		("Schedules", [
			("Tax Schedule", "Tax Schedule"),
			("Tax Schedule Entry", "Tax Schedule Entry"),
		]),
		("Reports", [
			("Law Explorer", "Law Explorer", "Report"),
		]),
	]),
	("Rates & Withholding", "Tax Rates And Withholding", [
		("Income Tax Rates", [
			("Tax Rate Slab", "Tax Rate Slab"),
			("Company Tax Rate", "Company Tax Rate"),
			("Super Tax Rate", "Super Tax Rate"),
		]),
		("Withholding", [
			("Withholding Tax Rate", "Withholding Tax Rate"),
			("Payment Nature", "Payment Nature"),
		]),
		("Credits, Exemptions & Penalties", [
			("Tax Credit Rule", "Tax Credit Rule"),
			("Exemption Rule", "Exemption Rule"),
			("Penalty Rule", "Penalty Rule"),
			("Default Surcharge Rate", "Default Surcharge Rate"),
		]),
		("Other Rates", [
			("Depreciation Rate", "Depreciation Rate"),
			("Property Valuation Table", "Property Valuation Table"),
			("Statutory Due Date", "Statutory Due Date"),
		]),
		("Reports", [
			("WHT Rate Finder", "WHT Rate Finder", "Report"),
		]),
	]),
	("Tax Workings", "Tax Workings", [
		("Income & Expense", [
			("Income Entry", "Income Entry"),
			("Expense Entry", "Expense Entry"),
		]),
		("Withholding Workings", [
			("Withholding Tax Deduction", "Withholding Tax Deduction"),
			("Payment WHT Voucher", "Payment WHT Voucher"),
		]),
		("Wealth & Advance Tax", [
			("Asset Register", "Asset Register"),
			("Liability Register", "Liability Register"),
			("Advance Tax Payment", "Advance Tax Payment"),
		]),
		("Reports", [
			("Payment WHT Summary", "Payment WHT Summary", "Report"),
			("Tax Rule Compliance Check", "Tax Rule Compliance Check", "Report"),
		]),
	]),
	("Tax Returns & Statements", "Tax Returns", [
		("Returns & Statements", [
			("Income Tax Return", "Income Tax Return"),
			("Wealth Statement", "Wealth Statement"),
			("Withholding Statement", "Withholding Statement"),
		]),
		("Reports", [
			("Tax Computation Summary", "Tax Computation Summary", "Report"),
			("WHT Reconciliation", "WHT Reconciliation", "Report"),
			("Filing Due Date Tracker", "Filing Due Date Tracker", "Report"),
		]),
	]),
]


def _workspace_route(name):
	return name.lower().replace(" ", "-")


def _build_content_and_shortcuts(sections):
	content = []
	shortcuts = []
	idx = 0
	for header, items in sections:
		idx += 1
		content.append(
			{
				"id": f"header-{idx}",
				"type": "header",
				"data": {"text": f'<span class="h4"><b>{header}</b></span>', "col": 12},
			}
		)
		for item in items:
			label, link_to = item[0], item[1]
			link_type = item[2] if len(item) > 2 else "DocType"
			idx += 1
			content.append({"id": f"shortcut-{idx}", "type": "shortcut", "data": {"shortcut_name": label, "col": 3}})
			if link_type == "URL":
				shortcuts.append({"label": label, "url": link_to, "type": "URL"})
			else:
				shortcuts.append({"label": label, "link_to": link_to, "type": link_type, "doc_view": ""})
		idx += 1
		content.append({"id": f"spacer-{idx}", "type": "spacer", "data": {"col": 12}})
	return content, shortcuts


def _make_workspace(name, module, sections, parent_page, sequence_id):
	content, shortcuts = _build_content_and_shortcuts(sections)
	doc = frappe.new_doc("Workspace")
	doc.name = name
	doc.label = name
	doc.title = name
	doc.module = module
	doc.public = 1
	doc.is_hidden = 0
	doc.icon = "book"
	doc.indicator_color = "green"
	doc.parent_page = parent_page or ""
	doc.sequence_id = sequence_id
	doc.content = json.dumps(content)
	for sc in shortcuts:
		doc.append("shortcuts", sc)
	doc.insert(ignore_permissions=True)


def create_workspace():
	all_names = [TOP_WORKSPACE] + [name for name, _module, _sections in CHILD_WORKSPACES]
	for name in all_names:
		if frappe.db.exists("Workspace", name):
			frappe.delete_doc("Workspace", name, force=True, ignore_permissions=True)

	module_tiles = [
		(name, f"/app/{_workspace_route(name)}", "URL")
		for name, _module, _sections in CHILD_WORKSPACES
	]
	_make_workspace(
		TOP_WORKSPACE,
		"Tax Client Management",
		[("Modules", module_tiles)],
		parent_page=None,
		sequence_id=1.0,
	)

	for i, (name, module, sections) in enumerate(CHILD_WORKSPACES, start=1):
		_make_workspace(name, module, sections, parent_page=TOP_WORKSPACE, sequence_id=float(i))

	# Best-effort - must never raise past this point, since a failure here
	# would otherwise mask that the workspaces themselves were created fine.
	try:
		for name in all_names:
			frappe.delete_doc_if_exists("Workspace Sidebar", name, force=True)
		frappe.clear_cache()
	except Exception:
		frappe.log_error(title="tax_pk: workspace cache/sidebar cleanup failed (workspaces themselves were created)")
