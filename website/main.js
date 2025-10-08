function performSearch() {
    const inputData = document.getElementById('searchInput').value;

    fetch('http://localhost:5000/search', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ search_term: inputData })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Erreur réseau ou réponse non OK');
        }
        return response.json();
    })
    .then(data => {
        const resultatDiv = document.getElementById('resultat-python');
        resultatDiv.innerHTML = ''; // Nettoie le contenu précédent

        if (data.links && data.links.length > 0) {
            console.log('Success:', data);
            data.links.forEach(link => {
                const linkElement = document.createElement('a');
                linkElement.href = link.trim();
                linkElement.textContent = link.trim();
                linkElement.target = '_blank'; // Ouvre dans un nouvel onglet
                resultatDiv.appendChild(linkElement);
                resultatDiv.appendChild(document.createElement('br')); // Ajoute un saut de ligne
            });
        } else {
            resultatDiv.textContent = "Aucun résultat trouvé.";
        }
    })
    .catch(error => {
        console.error('Problème lors de la requête:', error);
        document.getElementById('resultat-python').textContent = "Connexion au serveur échouée.";
    });
}