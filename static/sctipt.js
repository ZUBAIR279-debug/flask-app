// ====== LOGO Animation ======
anime({
    targets: '.logo h1',
    translateY: [-50, 0],
    opacity: [0, 1],
    duration: 1200,
    easing: 'easeOutExpo'
});

// ====== NAVBAR Animation ======
anime({
    targets: 'nav ul li',
    translateY: [-20, 0],
    opacity: [0, 1],
    delay: anime.stagger(200),
    duration: 1000,
    easing: 'easeOutQuad'
});

// ====== HERO Section Animation ======
anime({
    targets: '.hero h1, .hero p, .hero .cta-button',
    opacity: [0, 1],
    translateY: [40, 0],
    delay: anime.stagger(300, { start: 800 }),
    duration: 1200,
    easing: 'easeOutExpo'
});

// ====== SCROLL Animations (for sections like About, Contact, etc.) ======
const sections = document.querySelectorAll("section");

const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            anime({
                targets: entry.target.querySelectorAll("h2, p, .card"),
                translateY: [50, 0],
                opacity: [0, 1],
                delay: anime.stagger(200),
                duration: 1000,
                easing: 'easeOutExpo'
            });
            observer.unobserve(entry.target);
        }
    });
}, { threshold: 0.2 });

sections.forEach(section => observer.observe(section));

// ====== LOGIN PAGE Animation ======
if (document.querySelector('.login-container')) {
    anime({
        targets: '.login-container',
        scale: [0.8, 1],
        opacity: [0, 1],
        duration: 1000,
        easing: 'easeOutBack'
    });

    anime({
        targets: '.login-container input, .login-container button',
        translateY: [30, 0],
        opacity: [0, 1],
        delay: anime.stagger(200, { start: 500 }),
        duration: 800,
        easing: 'easeOutExpo'
    });
}

// ====== REGISTER PAGE Animation ======
if (document.querySelector('.register-container')) {
    anime({
        targets: '.register-container',
        scale: [0.8, 1],
        opacity: [0, 1],
        duration: 1000,
        easing: 'easeOutBack'
    });

    anime({
        targets: '.register-container input, .register-container button',
        translateY: [30, 0],
        opacity: [0, 1],
        delay: anime.stagger(200, { start: 500 }),
        duration: 800,
        easing: 'easeOutExpo'
    });
}
