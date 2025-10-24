// MittiWeb - JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all functionality
    initSmoothScrolling();
    initFormHandling();
    initAnimations();
    initTemplatePreviews();
    initPricingInteractions();
    initGetStartedButtons();
});

// Smooth scrolling for navigation links
function initSmoothScrolling() {
    const links = document.querySelectorAll('a[href^="#"]');
    
    links.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Form handling and validation
function initFormHandling() {
    const contactForm = document.getElementById('contactForm');
    
    if (contactForm) {
        contactForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            // Get form data
            const name = contactForm.querySelector('input[placeholder="Your Name"]').value;
            const phone = contactForm.querySelector('input[type="tel"]').value;
            const businessType = contactForm.querySelector('input[placeholder="Business Type"]').value;
            const message = contactForm.querySelector('textarea').value;
            
            // Basic validation
            if (!name || !phone || !businessType || !message) {
                showNotification('Please fill in all fields', 'error');
                return;
            }
            
            // Name validation
            if (name.trim().length < 2) {
                showNotification('Please enter a valid name (at least 2 characters)', 'error');
                return;
            }
            
            // Phone number validation
            const phoneRegex = /^[6-9]\d{9}$/;
            if (!phoneRegex.test(phone)) {
                showNotification('Please enter a valid 10-digit phone number starting with 6-9', 'error');
                return;
            }
            
            // Message validation
            if (message.trim().length < 10) {
                showNotification('Please enter a more detailed message (at least 10 characters)', 'error');
                return;
            }
            
            // Show loading state
            const submitButton = contactForm.querySelector('button[type="submit"]');
            const originalText = submitButton.textContent;
            submitButton.textContent = 'Sending...';
            submitButton.disabled = true;
            
            try {
                // Submit to Flask backend
                const response = await fetch('/api/contact', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        name: name,
                        phone: phone,
                        business_type: businessType,
                        message: message
                    })
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    // Create WhatsApp message
                    const whatsappMessage = `Hi! I'm interested in getting a website for my business.

Name: ${name}
Phone: ${phone}
Business Type: ${businessType}
Message: ${message}

Please contact me for more details.`;
                    
                    const whatsappUrl = `https://api.whatsapp.com/send?phone=918279354839?text=${encodeURIComponent(whatsappMessage)}`;
                    
                    // Open WhatsApp
                    window.open(whatsappUrl, '_blank');
                    
                    // Reset form
                    contactForm.reset();
                    showNotification(result.message || 'Message sent successfully! We will contact you soon.', 'success');
                } else {
                    console.error('API Error:', result);
                    // Even if API fails, still open WhatsApp as fallback
                    const whatsappMessage = `Hi! I'm interested in getting a website for my business.

Name: ${name}
Phone: ${phone}
Business Type: ${businessType}
Message: ${message}

Please contact me for more details.`;
                    
                    const whatsappUrl = `https://api.whatsapp.com/send?phone=918279354839?text=${encodeURIComponent(whatsappMessage)}`;
                    window.open(whatsappUrl, '_blank');
                    
                    contactForm.reset();
                    showNotification('Message sent via WhatsApp! We will contact you soon.', 'success');
                }
            } catch (error) {
                console.error('Network Error:', error);
                // Fallback: Open WhatsApp even if API fails
                const whatsappMessage = `Hi! I'm interested in getting a website for my business.

Name: ${name}
Phone: ${phone}
Business Type: ${businessType}
Message: ${message}

Please contact me for more details.`;
                
                const whatsappUrl = `https://api.whatsapp.com/send?phone=918279354839?text=${encodeURIComponent(whatsappMessage)}`;
                window.open(whatsappUrl, '_blank');
                
                contactForm.reset();
                showNotification('Message sent via WhatsApp! We will contact you soon.', 'success');
            } finally {
                // Reset button state
                submitButton.textContent = originalText;
                submitButton.disabled = false;
            }
        });
    }
}

// Show notification messages
function showNotification(message, type = 'info') {
    // Remove existing notifications
    const existingNotification = document.querySelector('.notification');
    if (existingNotification) {
        existingNotification.remove();
    }
    
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg transition-all duration-300 transform translate-x-full`;
    
    // Set notification style based on type
    if (type === 'success') {
        notification.classList.add('bg-green-500', 'text-white');
    } else if (type === 'error') {
        notification.classList.add('bg-red-500', 'text-white');
    } else {
        notification.classList.add('bg-blue-500', 'text-white');
    }
    
    notification.textContent = message;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.classList.remove('translate-x-full');
    }, 100);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        notification.classList.add('translate-x-full');
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 5000);
}

// Initialize scroll animations
function initAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-fadeInUp');
            }
        });
    }, observerOptions);
    
    // Observe elements for animation
    const animatedElements = document.querySelectorAll('.p-4, .p-6, .template-card, .pricing-card');
    animatedElements.forEach(el => {
        observer.observe(el);
    });
}

// Template preview functionality
function initTemplatePreviews() {
    const templateLinks = document.querySelectorAll('.template-card a[href="#"]');
    
    templateLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const templateName = this.closest('.template-card').querySelector('h3').textContent;
            showTemplateModal(templateName);
        });
    });
}

// Show template preview modal
function showTemplateModal(templateName) {
    // Create modal
    const modal = document.createElement('div');
    modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4';
    modal.innerHTML = `
        <div class="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div class="p-6">
                <div class="flex justify-between items-center mb-4">
                    <h3 class="text-2xl font-bold">${templateName} Preview</h3>
                    <button class="close-modal text-gray-500 hover:text-gray-700 text-2xl">&times;</button>
                </div>
                <div class="space-y-4">
                    <p class="text-gray-600">This is a preview of the ${templateName.toLowerCase()} template. Contact us to see the full live demo.</p>
                    <div class="bg-gray-100 p-8 rounded-lg text-center">
                        <div class="text-6xl mb-4">🖥️</div>
                        <p class="text-lg font-semibold">Template Preview</p>
                        <p class="text-gray-600">Full preview available upon request</p>
                    </div>
                    <div class="flex gap-4 justify-center">
                        <button class="bg-green-600 text-white px-6 py-2 rounded-lg hover:bg-green-700 transition">
                            Request Full Demo
                        </button>
                        <button class="close-modal bg-gray-500 text-white px-6 py-2 rounded-lg hover:bg-gray-600 transition">
                            Close
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Add to page
    document.body.appendChild(modal);
    
    // Close modal functionality
    const closeModal = () => {
        modal.remove();
    };
    
    modal.querySelectorAll('.close-modal').forEach(btn => {
        btn.addEventListener('click', closeModal);
    });
    
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            closeModal();
        }
    });
    
    // Close on escape key
    const handleEscape = (e) => {
        if (e.key === 'Escape') {
            closeModal();
            document.removeEventListener('keydown', handleEscape);
        }
    };
    document.addEventListener('keydown', handleEscape);
}

// Pricing interactions
function initPricingInteractions() {
    const pricingCards = document.querySelectorAll('.pricing-card');
    
    pricingCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-10px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });
}

// Utility function to format phone numbers
function formatPhoneNumber(phone) {
    const cleaned = phone.replace(/\D/g, '');
    const match = cleaned.match(/^(\d{3})(\d{3})(\d{4})$/);
    if (match) {
        return '(' + match[1] + ') ' + match[2] + '-' + match[3];
    }
    return phone;
}

// Add loading states to buttons
function addLoadingState(button, text = 'Loading...') {
    const originalText = button.textContent;
    button.textContent = text;
    button.disabled = true;
    button.classList.add('opacity-75');
    
    return () => {
        button.textContent = originalText;
        button.disabled = false;
        button.classList.remove('opacity-75');
    };
}

// Initialize WhatsApp click tracking
function trackWhatsAppClicks() {
    const whatsappLinks = document.querySelectorAll('a[href*="wa.me"]');
    
    whatsappLinks.forEach(link => {
        link.addEventListener('click', function() {
            // Track WhatsApp clicks (you can integrate with analytics here)
            console.log('WhatsApp link clicked');
        });
    });
}

// Initialize all tracking
trackWhatsAppClicks();

// Initialize Get Started buttons
function initGetStartedButtons() {
    const getStartedButtons = document.querySelectorAll('[id^="get-started-"]');
    
    getStartedButtons.forEach(button => {
        button.addEventListener('click', function() {
            const plan = this.getAttribute('data-plan');
            const price = this.getAttribute('data-price');
            showPlanSelectionModal(plan, price);
        });
    });
}

// Show plan selection modal
function showPlanSelectionModal(plan, price) {
    const planNames = {
        'basic': 'Basic Plan',
        'standard': 'Standard Plan', 
        'premium': 'Premium Plan'
    };
    
    const planFeatures = {
        'basic': [
            '1-page responsive website',
            'Contact form integration',
            'Mobile-friendly design',
            '7-day delivery'
        ],
        'standard': [
            '3-4 page responsive website',
            'Photo gallery & Google Maps',
            'Social media integration',
            'Basic SEO optimization',
            '7-day delivery'
        ],
        'premium': [
            'Fully custom website',
            'Blog + Advanced SEO',
            'WhatsApp chat integration',
            'E-commerce functionality',
            '7-day delivery + 1 month support'
        ]
    };
    
    // Create modal
    const modal = document.createElement('div');
    modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4 modal-enter';
    modal.innerHTML = `
        <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto modal-content">
            <div class="p-6 md:p-8">
                <div class="flex justify-between items-center mb-6">
                    <h3 class="text-2xl md:text-3xl font-bold text-gray-800">${planNames[plan]} - ₹${price}</h3>
                    <button class="close-plan-modal text-gray-500 hover:text-gray-700 text-3xl">&times;</button>
                </div>
                
                <div class="mb-6">
                    <h4 class="text-lg font-semibold text-gray-800 mb-3">What's included:</h4>
                    <ul class="space-y-2">
                        ${planFeatures[plan].map(feature => `
                            <li class="flex items-center">
                                <span class="w-5 h-5 bg-green-100 rounded-full flex items-center justify-center mr-3 flex-shrink-0">
                                    <span class="text-green-600 text-sm">✓</span>
                                </span>
                                <span class="text-gray-700">${feature}</span>
                            </li>
                        `).join('')}
                    </ul>
                </div>
                
                <div class="bg-green-50 rounded-lg p-4 mb-6">
                    <p class="text-green-700 text-center font-medium">
                        🌱 Includes 10% donation to Bihar development
                    </p>
                </div>
                
                <div class="space-y-4">
                    <p class="text-gray-600 text-center">
                        Ready to get started? Fill out the form below and we'll contact you within 24 hours!
                    </p>
                    
                    <form id="planContactForm" class="space-y-4">
                        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <input type="text" placeholder="Your Name" class="border border-gray-300 rounded-lg p-3 w-full focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-300" required>
                            <input type="tel" placeholder="Phone Number" class="border border-gray-300 rounded-lg p-3 w-full focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-300" required>
                        </div>
                        <input type="email" placeholder="Email Address" class="border border-gray-300 rounded-lg p-3 w-full focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-300" required>
                        <input type="text" placeholder="Business Name" class="border border-gray-300 rounded-lg p-3 w-full focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-300" required>
                        <textarea placeholder="Tell us about your business and any specific requirements..." class="border border-gray-300 rounded-lg p-3 w-full focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-300" rows="3" required></textarea>
                        
                        <input type="hidden" name="selected_plan" value="${plan}">
                        <input type="hidden" name="selected_price" value="${price}">
                        
                        <div class="flex flex-col sm:flex-row gap-3">
                            <button type="submit" class="flex-1 bg-gradient-to-r from-green-600 to-green-700 text-white py-3 px-6 rounded-lg font-semibold hover:from-green-700 hover:to-green-800 transition-all duration-300 transform hover:scale-105">
                                Submit Request
                            </button>
                            <button type="button" class="close-plan-modal bg-gray-500 text-white py-3 px-6 rounded-lg font-semibold hover:bg-gray-600 transition-all duration-300">
                                Cancel
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    `;
    
    // Add to page
    document.body.appendChild(modal);
    
    // Close modal functionality
    const closeModal = () => {
        modal.remove();
    };
    
    modal.querySelectorAll('.close-plan-modal').forEach(btn => {
        btn.addEventListener('click', closeModal);
    });
    
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            closeModal();
        }
    });
    
    // Close on escape key
    const handleEscape = (e) => {
        if (e.key === 'Escape') {
            closeModal();
            document.removeEventListener('keydown', handleEscape);
        }
    };
    document.addEventListener('keydown', handleEscape);
    
    // Handle form submission
    const planForm = modal.querySelector('#planContactForm');
    planForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const formData = new FormData(this);
        const name = formData.get('name') || this.querySelector('input[placeholder="Your Name"]').value;
        const phone = formData.get('phone') || this.querySelector('input[type="tel"]').value;
        const email = formData.get('email') || this.querySelector('input[type="email"]').value;
        const businessName = formData.get('business_name') || this.querySelector('input[placeholder="Business Name"]').value;
        const message = formData.get('message') || this.querySelector('textarea').value;
        const selectedPlan = formData.get('selected_plan');
        const selectedPrice = formData.get('selected_price');
        
        // Basic validation
        if (!name || !phone || !email || !businessName || !message) {
            showNotification('Please fill in all fields', 'error');
            return;
        }
        
        // Phone validation
        const phoneRegex = /^[6-9]\d{9}$/;
        if (!phoneRegex.test(phone)) {
            showNotification('Please enter a valid 10-digit phone number', 'error');
            return;
        }
        
        // Email validation
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(email)) {
            showNotification('Please enter a valid email address', 'error');
            return;
        }
        
        // Show loading state
        const submitButton = this.querySelector('button[type="submit"]');
        const originalText = submitButton.textContent;
        submitButton.textContent = 'Submitting...';
        submitButton.disabled = true;
        
        try {
            // Create WhatsApp message
            const whatsappMessage = `Hi! I'm interested in the ${planNames[selectedPlan]} (₹${selectedPrice}).

👤 Name: ${name}
📞 Phone: ${phone}
📧 Email: ${email}
🏢 Business: ${businessName}
📋 Plan: ${planNames[selectedPlan]} - ₹${selectedPrice}

💬 Message: ${message}

Please contact me for more details.`;
            
            const whatsappUrl = `https://api.whatsapp.com/send?phone=918279354839?text=${encodeURIComponent(whatsappMessage)}`;
            
            // Open WhatsApp
            window.open(whatsappUrl, '_blank');
            
            // Close modal
            closeModal();
            showNotification('Request submitted! We will contact you within 24 hours.', 'success');
            
        } catch (error) {
            console.error('Error:', error);
            showNotification('An error occurred. Please try again.', 'error');
        } finally {
            // Reset button state
            submitButton.textContent = originalText;
            submitButton.disabled = false;
        }
    });
}

// Add CSS for animations and modal styles
const style = document.createElement('style');
style.textContent = `
    .animate-fadeInUp {
        animation: fadeInUp 0.6s ease-out forwards;
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Modal animations */
    .modal-enter {
        animation: modalEnter 0.3s ease-out forwards;
    }
    
    @keyframes modalEnter {
        from {
            opacity: 0;
            transform: scale(0.9) translateY(-20px);
        }
        to {
            opacity: 1;
            transform: scale(1) translateY(0);
        }
    }
    
    /* Ensure modal is responsive */
    @media (max-width: 640px) {
        .modal-content {
            margin: 1rem;
            max-height: calc(100vh - 2rem);
        }
    }
`;
document.head.appendChild(style);
