// Données des projets avec contenu détaillé
const projectsData = {
"sae-voltmetre": {
    title: "SAE Voltmètre Numérique",
    image: "../BUT2/image/voltmètre.png",
    description: "Conception et réalisation d'un voltmètre numérique capable de mesurer des tensions continues de 0 à 14V avec une précision de ±0.5%. Le système intègre un ATtiny85 pour l'acquisition, une transmission SPI vers STM32 pour le traitement et un afficheur LCD tactile pour la visualisation.",
    technologies: ["STM32CubeIDE", "STM32CubeMX", "CodeVision AVR", "KiCad", "Inkscape", "Communication SPI", "ATtiny85", "LCD-Image-Converter"],
    fullProjectLink: "../BUT2/SAE_1/SAE1.html",
    content: `
        <h4>Fonctionnalités implémentées :</h4>
        <ul>
            <li>Acquisition de tension 0-14V DC avec ATtiny85</li>
            <li>Transmission SPI entre ATtiny85 et STM32F429</li>
            <li>Interface graphique tactile avec fond personnalisé</li>
            <li>Boutons START/STOP, SAVE et ERASE fonctionnels</li>
            <li>Système d'historique des mesures</li>
            <li>Affichage temps réel avec résolution 10mV</li><
        </ul>
        
        <h4>Défis relevés :</h4>
        <ul>
            <li>Conception PCB pour programmation ATtiny85</li>
            <li>Configuration liaison SPI maître-esclave</li>
            <li>Création interface utilisateur avec Inkscape</li>
            <li>Conversion et intégration d'images pour STM32</li>
            <li>Calibrage précis pour atteindre ±0.5% de précision</li>
            <li>Programmation ATtiny85 avec USBasp et avrdude</li>
        </ul>
    `
},

"sae-capteur": {
    title: "SAE Capteur Cardiaque",
    image: "../BUT2/image/capteur.png",
    description: "Développement d'un système de mesure du rythme cardiaque utilisant un capteur PPG (Photopléthysmographie). Le projet comprenait l'acquisition du signal, le filtrage des artefacts, la transmission sans fil entre ATtiny85 et STM32, et l'affichage en temps réel sur interface graphique.",
    technologies: ["STM32CubeIDE", "STM32CubeMX", "SimulIDE", "LTspice", "CodeVision AVR", "KiCad", "Communication UART", "Modules RF Linx", "Capteur PPG"],
    fullProjectLink: "../BUT2/SAE_2/SAE2.html",
    content: `
        <h4>Fonctionnalités implémentées :</h4>
        <ul>
            <li>Acquisition d'un signal</li>
            <li>Filtrage et conditionnement du signal analogique</li>
            <li>Conversion des données en BPM</li>
            <li>Transmission sans fil des trames UART</li>
            <li>Interface graphique avec affichage principal et historique</li>
            <li>Pages de débogage pour validation système</li>
        </ul>
        
        <h4>Défis relevés :</h4>
        <ul>
            <li>Synchronisation des communications UART sans fil</li>
            <li>Développement d'interface sans TouchGFX (solution alternative)</li>
            <li>Débogage matériel sur ATtiny85 sans port série</li>
        </ul>
    `
}
};

// Variables globales
let currentProjectIndex = 0;
const projectIds = Object.keys(projectsData);

// Initialisation au chargement
document.addEventListener('DOMContentLoaded', function() {
    // Gestion des clics sur les cartes
    document.querySelectorAll('.project-card').forEach((card, index) => {
        card.addEventListener('click', (e) => {
            if (!e.target.classList.contains('details-btn')) return;
            
            currentProjectIndex = index;
            openModal(projectIds[currentProjectIndex]);
        });
    });

    // Fermeture du modal
    document.querySelector('.close-modal').addEventListener('click', closeModal);

    // Fermer en cliquant en dehors
    document.getElementById('project-modal').addEventListener('click', (e) => {
        if (e.target === document.getElementById('project-modal')) {
            closeModal();
        }
    });

    // Navigation entre projets
    document.getElementById('prev-project').addEventListener('click', () => navigateProjects(-1));
    document.getElementById('next-project').addEventListener('click', () => navigateProjects(1));

    // Navigation au clavier
    document.addEventListener('keydown', (e) => {
        const modal = document.getElementById('project-modal');
        if (modal.style.display === 'block') {
            if (e.key === 'Escape') closeModal();
            if (e.key === 'ArrowLeft') navigateProjects(-1);
            if (e.key === 'ArrowRight') navigateProjects(1);
        }
    });

    // Marquer le body comme chargé
    document.body.classList.add('loaded');
});

// Ouvrir le modal avec un projet spécifique
function openModal(projectId) {
    const project = projectsData[projectId];
    const modal = document.getElementById('project-modal');
    
    // Remplir le modal
    document.getElementById('modal-title').textContent = project.title;
    document.getElementById('modal-image').src = project.image;
    document.getElementById('modal-image').alt = project.title;
    document.getElementById('modal-description').textContent = project.description;
    document.getElementById('modal-content').innerHTML = project.content;
    document.getElementById('full-project-link').href = project.fullProjectLink;

    // Mise à jour des technologies
    const techContainer = document.querySelector('.tech-used');
    techContainer.innerHTML = '';
    project.technologies.forEach(tech => {
        const tag = document.createElement('span');
        tag.textContent = tech;
        techContainer.appendChild(tag);
    });

    // Mettre à jour le compteur
    updateProjectCounter();

    // Afficher le modal
    modal.style.display = "block";
    document.body.style.overflow = "hidden";
    modal.setAttribute('aria-hidden', 'false');
}

// Fermer le modal
function closeModal() {
    const modal = document.getElementById('project-modal');
    modal.style.display = "none";
    document.body.style.overflow = "auto";
    modal.setAttribute('aria-hidden', 'true');
}

// Navigation entre projets
function navigateProjects(direction) {
    currentProjectIndex += direction;
    
    // Gérer les limites
    if (currentProjectIndex < 0) {
        currentProjectIndex = projectIds.length - 1;
    } else if (currentProjectIndex >= projectIds.length) {
        currentProjectIndex = 0;
    }
    
    openModal(projectIds[currentProjectIndex]);
}

// Mettre à jour le compteur de projets
function updateProjectCounter() {
    document.getElementById('project-counter').textContent = 
        `${currentProjectIndex + 1}/${projectIds.length}`;
}

// Fonction de copie améliorée
function copyText(text, element) {
    navigator.clipboard.writeText(text).then(() => {
        const copyEl = element.classList.contains('copy-text') ? element : element.querySelector('.copy-text');
        copyEl.classList.add('copied');
        setTimeout(() => copyEl.classList.remove('copied'), 2000);
    }).catch(err => {
        console.error('Erreur:', err);
        // Fallback pour anciens navigateurs
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        
        // Feedback même en cas d'erreur
        const copyEl = element.classList.contains('copy-text') ? element : element.querySelector('.copy-text');
        copyEl.classList.add('copied');
        setTimeout(() => copyEl.classList.remove('copied'), 2000);
    });
}