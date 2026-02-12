// State of Agents - Scroll Animations & Interactions

document.addEventListener('DOMContentLoaded', () => {
    // Intersection Observer for stat sections
    const statSections = document.querySelectorAll('[data-stat]');
    
    const observerOptions = {
        root: null,
        rootMargin: '-10% 0px -10% 0px',
        threshold: 0.3
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                
                // Trigger number animation
                const numberEl = entry.target.querySelector('.stat-number');
                if (numberEl && !numberEl.classList.contains('animated')) {
                    animateNumber(numberEl);
                    numberEl.classList.add('animated');
                }
            }
        });
    }, observerOptions);
    
    statSections.forEach(section => {
        observer.observe(section);
    });
    
    // Number animation
    function animateNumber(el) {
        const value = el.dataset.value;
        const prefix = el.dataset.prefix || '';
        const suffix = el.dataset.suffix || '';
        const format = el.dataset.format;
        
        // Skip animation for text values like "3 of 5" or "Base"
        if (!value) return;
        
        const targetValue = parseFloat(value);
        const duration = 1500;
        const startTime = performance.now();
        
        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Ease out cubic
            const easeProgress = 1 - Math.pow(1 - progress, 3);
            const currentValue = targetValue * easeProgress;
            
            let displayValue;
            if (format === 'int') {
                displayValue = Math.round(currentValue).toLocaleString();
            } else {
                displayValue = currentValue.toFixed(value.includes('.') ? value.split('.')[1].length : 0);
            }
            
            el.textContent = `${prefix}${displayValue}${suffix}`;
            
            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }
        
        requestAnimationFrame(update);
    }
    
    // Email form handling
    const form = document.getElementById('subscribeForm');
    const status = document.getElementById('subscribeStatus');
    
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const email = form.querySelector('input[name="email"]').value;
            const button = form.querySelector('button');
            
            // Disable button during submission
            button.disabled = true;
            button.textContent = 'Submitting...';
            
            try {
                // For now, store in localStorage as placeholder
                // Replace with actual API endpoint (Resend, Mailchimp, etc.)
                const subscribers = JSON.parse(localStorage.getItem('soa_subscribers') || '[]');
                
                if (!subscribers.includes(email)) {
                    subscribers.push(email);
                    localStorage.setItem('soa_subscribers', JSON.stringify(subscribers));
                }
                
                // Show success
                status.textContent = "You're on the list. We'll email you when the report launches.";
                status.style.color = '#4A90D9';
                form.querySelector('input').value = '';
                
                // If you want to send to an API endpoint, uncomment below:
                // const response = await fetch('/api/subscribe', {
                //     method: 'POST',
                //     headers: { 'Content-Type': 'application/json' },
                //     body: JSON.stringify({ email })
                // });
                // if (!response.ok) throw new Error('Subscription failed');
                
            } catch (error) {
                status.textContent = 'Something went wrong. Please try again.';
                status.style.color = '#f85149';
            } finally {
                button.disabled = false;
                button.textContent = 'Notify me';
            }
        });
    }
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});
