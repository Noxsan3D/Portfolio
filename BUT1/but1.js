// Données des projets avec contenu détaillé
const projectsData = {
    sae1: {
        title: "SAE 1 - Tests carte commande moteur",
        image: "../BUT1/image/SAE1.png",
        description: "Validation des fonctionnalités d'une carte moteur pour robot en s'appuyant sur sa fiche technique (datasheet). Tests des différentes fonctionnalités comme le contrôle de la vitesse et du sens de rotation des moteurs.",
        technologies: ["Oscilloscope", "Alimentation stabilisée", "GBF", "Multimètre"],
        fullProjectLink: "../BUT1/SAE1/SAE1.html",
        content: ``
    },
    sae2: {
        title: "SAE 2 - Réalisation d'un sonomètre",
        image: "../BUT1/image/SAE2.png",
        description: "Conception d'un sonomètre avec visualisation par LED tricolores et interface logicielle. Le système mesure les niveaux sonores avec des LED vertes (faible), jaunes (modéré) et rouges (élevé).",
        technologies: ["KiCad", "Python", "STM32", "Soudure"],
        fullProjectLink: "../BUT1/SAE2/SAE2.html",
        content: ``
    },
    sae3: {
        title: "SAE 3 - Robot suiveur de ligne",
        image: "../BUT1/image/SAE3.png",
        description: "Conception et réalisation d'un robot autonome capable de suivre une ligne sans microcontrôleur, utilisant uniquement des circuits électroniques et composants discrets.",
        technologies: ["Circuits électroniques", "PWM", "Comparateurs", "Portes logiques"],
        fullProjectLink: "../BUT1/SAE3/SAE3.html",
        content: ``
    },
    sae4: {
        title: "SAE 4 - Portfolio numérique",
        image: "../BUT1/image/SAE4.png",
        description: "Création d'un portfolio web présentant mes compétences et réalisations.",
        technologies: ["HTML", "CSS", "JavaScript"],
        fullProjectLink: "../BUT1/SAE4/SAE4.html",
        content: ``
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

    // Navigation au clavier (sans la touche espace)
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
        // Feedback visuel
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