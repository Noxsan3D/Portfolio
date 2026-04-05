
// Initialisation de la carte
function initMap() {
    var map = L.map('map').setView([45.64782788378953, 0.13669810738204935], 16);
    
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    
    L.marker([45.64782788378953, 0.13669810738204935]).addTo(map)
        .bindPopup("<b>IUT d'Angoulême</b><br>4 Av. de Varsovie, 16000 Angoulême")
        .openPopup();
}

// Modifier la fonction copyText()
function copyText(text, element) {
    navigator.clipboard.writeText(text).then(() => {
        const copyEl = element.classList.contains('copy-text') ? element : element.querySelector('.copy-text');
        copyEl.classList.add('copied');
        setTimeout(() => copyEl.classList.remove('copied'), 2000);
    }).catch(err => {
        console.error('Erreur:', err);
    });
}

// Initialisation au chargement
document.addEventListener('DOMContentLoaded', function() {
    initMap();
});

