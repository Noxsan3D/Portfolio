document.addEventListener('DOMContentLoaded', function() {
    // 1. Animation de fondu au chargement
    document.body.style.opacity = '1';
    
    // 2. Lazy loading des images
    if ('IntersectionObserver' in window) {
        const lazyImages = document.querySelectorAll('.sae-image[loading="lazy"], .gallery-grid img[loading="lazy"]');
        
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                    }
                    observer.unobserve(img);
                }
            });
        });

        lazyImages.forEach(img => {
            if (img.dataset.src) {
                imageObserver.observe(img);
            }
        });
    }

    /* --- LOGIQUE LIGHTBOX --- */
    
    const modal = document.getElementById("imageLightbox");
    const modalImg = document.getElementById("lightbox-img");
    const modalVid = document.getElementById("lightbox-video");
    const captionText = document.getElementById("lightbox-caption");
    const closeBtn = document.querySelector(".close-lightbox");
    
    // Sélectionner TOUS les médias cliquables
    const mediaElements = document.querySelectorAll('.sae-image, .sae-video');

    mediaElements.forEach(media => {
        media.addEventListener('click', function(e) {
            e.preventDefault(); 
            
            modal.style.display = "block";
            document.body.style.overflow = "hidden"; // Bloquer le scroll
            
            // Si c'est une IMAGE
            if (this.tagName === 'IMG') {
                modalVid.style.display = "none";
                modalVid.pause();
                
                modalImg.style.display = "block";
                modalImg.src = this.src;
                captionText.innerHTML = this.alt || "Aperçu image";
            } 
            // Si c'est une VIDÉO
            else if (this.tagName === 'VIDEO') {
                modalImg.style.display = "none";
                
                modalVid.style.display = "block";
                const src = this.querySelector('source') ? this.querySelector('source').src : this.src;
                modalVid.src = src;
                
                captionText.innerHTML = "Vidéo de démonstration";
                modalVid.play();
            }
        });
    });

    // Fonction de fermeture unifiée
    function closeLightbox() {
        modal.style.display = "none";
        document.body.style.overflow = "auto";
        
        // Arrêter la vidéo
        modalVid.pause();
        modalVid.currentTime = 0;
        modalVid.src = "";
    }

    // Gestionnaires de fermeture
    if(closeBtn) closeBtn.addEventListener('click', closeLightbox);
    
    modal.addEventListener('click', function(e) {
        if (e.target === modal) closeLightbox();
    });

    document.addEventListener('keydown', function(e) {
        if (e.key === "Escape" && modal.style.display === "block") closeLightbox();
    });
});

// 3. Fonction de copie dans le presse-papier
function copyText(text, element) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showCopyFeedback(element);
        }).catch(err => {
            console.error('Erreur de copie:', err);
            fallbackCopyText(text, element);
        });
    } else {
        fallbackCopyText(text, element);
    }
}

function fallbackCopyText(text, element) {
    const textarea = document.createElement('textarea');
    textarea.value = text;
    document.body.appendChild(textarea);
    textarea.select();
    try {
        document.execCommand('copy');
        showCopyFeedback(element);
    } catch (err) {
        console.error('Fallback: Impossible de copier', err);
    }
    document.body.removeChild(textarea);
}

function showCopyFeedback(element) {
    element.classList.add('copied');
    setTimeout(() => element.classList.remove('copied'), 2000);
}