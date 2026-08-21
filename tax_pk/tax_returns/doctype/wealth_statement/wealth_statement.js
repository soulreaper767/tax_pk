frappe.ui.form.on("Wealth Statement", {
	refresh(frm) {
		if (!frm.is_new()) {
			frm.add_custom_button(__("Compute Wealth Statement"), () => {
				frm.call("compute_wealth_statement").then(() => {
					frm.reload_doc();
				});
			});
		}
	},
});
