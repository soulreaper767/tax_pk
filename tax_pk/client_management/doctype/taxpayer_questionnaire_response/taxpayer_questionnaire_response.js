frappe.ui.form.on("Taxpayer Questionnaire Response", {
	refresh(frm) {
		if (!frm.is_new()) {
			frm.add_custom_button(__("Resolve Applicable Provisions"), () => {
				frm.call("resolve_applicable_provisions").then(() => {
					frm.reload_doc();
				});
			});
		}
	},
});
