document.addEventListener('DOMContentLoaded', function() {
    // 1. Animation de fondu au chargement
    document.body.style.opacity = '1';
    
    // 2. Lazy loading des images pour la performance
    if ('IntersectionObserver' in window) {
        const lazyImages = document.querySelectorAll('.sae-image[loading="lazy"]');
        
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

    /* --- LOGIQUE LIGHTBOX (Agrandissement des images) --- */
    
    const modal = document.getElementById("imageLightbox");
    const modalImg = document.getElementById("lightbox-img");
    const modalVid = document.getElementById("lightbox-video");
    const captionText = document.getElementById("lightbox-caption");
    const closeBtn = document.querySelector(".close-lightbox");
    
    // Sélectionner toutes les images cliquables dans les tableaux
    const mediaElements = document.querySelectorAll('.sae-image');

    mediaElements.forEach(media => {
        media.addEventListener('click', function() {
            modal.style.display = "flex";
            modal.style.flexDirection = "column";
            modal.style.justifyContent = "center";
            
            // C'est une image
            modalVid.style.display = "none";
            modalVid.pause();
            modalImg.style.display = "block";
            modalImg.src = this.src || this.dataset.src;
            captionText.innerHTML = this.alt;
        });
    });

    // Fonction pour fermer la lightbox
    function closeLightbox() {
        modal.style.display = "none";
        
        // Arrêter la vidéo si c'en est une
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
        if (e.key === "Escape" && modal.style.display !== "none") closeLightbox();
    });
});

// 3. Fonction de copie dans le presse-papier (pour le Footer)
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
    const originalText = element.innerText;
    element.innerText = "Copié ! ✓";
    element.style.color = "#4CAF50";
    
    setTimeout(() => {
        element.innerText = originalText;
        element.style.color = "";
    }, 2000);
}