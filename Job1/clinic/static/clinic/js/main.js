// Small shared JavaScript file loaded on every page.
document.addEventListener("DOMContentLoaded", function () {
    // Add a confirmation before leaving an enquiry form with content.
    const enquiryForm = document.querySelector("form[action$='/enquiry/']");
    if (enquiryForm) {
        enquiryForm.addEventListener("submit", function () {
            const submitButton = enquiryForm.querySelector("button[type='submit']");
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.textContent = "Submitting...";
            }
        });
    }
});
