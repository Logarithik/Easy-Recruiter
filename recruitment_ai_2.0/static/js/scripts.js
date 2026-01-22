// Form validation and interactivity
document.addEventListener('DOMContentLoaded', function() {
    // Your code goes here
    console.log("Page loaded successfully!");

    // Example: form validation
    const form = document.querySelector('form');
    form.addEventListener('submit', function(e) {
        if (form.checkValidity() === false) {
            e.preventDefault();
            e.stopPropagation();
            alert("Please fill all required fields!");
        }
        form.classList.add('was-validated');
    });
});
