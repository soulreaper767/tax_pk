frappe.ui.form.on("Income Tax Return", {
	refresh(frm) {
		if (!frm.is_new()) {
			frm.add_custom_button(__("Compute Return"), () => {
				frm.call("compute_return").then(() => {
					frm.reload_doc();
				});
			});
		}
	},
});
