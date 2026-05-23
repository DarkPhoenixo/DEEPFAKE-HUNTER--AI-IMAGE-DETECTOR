
document.getElementById('upload-form').addEventListener('submit', function() {
    // Disable button and show loading
    const button = this.querySelector('button');
    button.disabled = true;
    button.textContent = 'Analyzing...';
    
    // Re-enable after a short delay 
    setTimeout(() => {
        button.disabled = false;
        button.textContent = 'Analyze Image';
    }, 1000); 
});