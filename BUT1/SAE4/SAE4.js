// Fonction pour copier du texte avec notification stylisée
function copyText(text) {
    navigator.clipboard.writeText(text).then(() => {
        // Créer une notification
        const notification = document.createElement('div');
        notification.className = 'copy-notification';
        notification.textContent = `Copié : ${text}`;
        
        // Styles de la notification
        notification.style.position = 'fixed';
        notification.style.bottom = '30px';
        notification.style.right = '30px';
        notification.style.backgroundColor = '#00439c';
        notification.style.color = 'white';
        notification.style.padding = '12px 24px';
        notification.style.borderRadius = '6px';
        notification.style.boxShadow = '0 4px 12px rgba(0,0,0,0.2)';
        notification.style.zIndex = '10000';
        notification.style.animation = 'fadeInOut 2.5s ease-in-out';
        notification.style.fontFamily = "'Rajdhani', sans-serif";
        notification.style.fontWeight = '600';
        
        document.body.appendChild(notification);
        
        // Supprimer la notification après 2.5 secondes
        setTimeout(() => {
            notification.style.animation = 'fadeOut 0.5s ease-in-out forwards';
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 500);
        }, 2000);
    }).catch(err => {
        console.error('Erreur lors de la copie :', err);
        alert('Une erreur est survenue lors de la copie');
    });
}

// Ajouter les styles d'animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeInOut {
        0% { opacity: 0; transform: translateY(20px); }
        20% { opacity: 1; transform: translateY(0); }
        80% { opacity: 1; transform: translateY(0); }
        100% { opacity: 0; transform: translateY(-20px); }
    }
    @keyframes fadeOut {
        to { opacity: 0; transform: translateY(20px); }
    }
`;
document.head.appendChild(style);

// Animation des images au survol
document.querySelectorAll('.sae-image').forEach(img => {
    img.addEventListener('mouseenter', () => {
        img.style.transition = 'all 0.3s ease';
    });
});

// Animation des liens de navigation
document.querySelectorAll('.main-nav a, .footer-section a').forEach(link => {
    link.addEventListener('mouseenter', () => {
        link.style.transition = 'all 0.3s ease';
    });
});

// Highlight des lignes du tableau
document.querySelectorAll('.sae-table tr').forEach(row => {
    row.addEventListener('mouseenter', () => {
        row.style.transition = 'background-color 0.2s ease';
    });
});

// Initialisation
document.addEventListener('DOMContentLoaded', () => {
    console.log('Page SAE4 chargée avec le style SAE3');
});