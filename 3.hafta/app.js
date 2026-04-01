// App State
let items = JSON.parse(localStorage.getItem('kulturizi_items')) || [];
let currentFilter = 'dashboard';
let editingId = null;

// Mock database for AI suggestions
const aiDatabase = [
    { title: "Dune", type: "book", reason: "Bilim kurgu başyapıtlarını seviyorsunuz gibi görünüyor.", desc: "Frank Herbert'in epik bilim kurgu şaheseri." },
    { title: "Interstellar", type: "movie", reason: "Derin uzay ve zaman temaları tam size göre.", desc: "Christopher Nolan tarafından yönetilen bir görsel şölen." },
    { title: "Körlük", type: "book", reason: "Distopik ve psikolojik türde ilgilerinize dayanarak.", desc: "José Saramago'nun sarsıcı bir eseri." },
    { title: "Parazit", type: "movie", reason: "Hikaye anlatımına önem veriyor olmanıza istinaden.", desc: "Bong Joon Ho'nun Oscar ödüllü başyapıtı." },
    { title: "Suç ve Ceza", type: "book", reason: "Klasikleri ve derin karakter analizlerini seviyorsunuz.", desc: "Dostoyevski'nin unutulmaz romanı." },
    { title: "Matrix", type: "movie", reason: "Aksiyon dolu zeki filmlere olan ilginizden.", desc: "Wachowski kardeşlerin gişe rekorları kıran serisi." },
    { title: "Vakıf", type: "book", reason: "Geniş evrenli bilim kurgu serilerini sevdiğiniz için.", desc: "Isaac Asimov'un ünlü bilim kurgu serisi." },
    { title: "Yıldız Savaşları", type: "movie", reason: "Epik bilim kurgu maceralarını beğenebilirsiniz.", desc: "George Lucas'ın kült serisi." }
];

// DOM Elements
const modal = document.getElementById('modal');
const addBtn = document.getElementById('add-btn');
const closeBtn = document.querySelector('.close-modal');
const itemForm = document.getElementById('item-form');
const boardsContainer = document.getElementById('boards');
const recommendationsView = document.getElementById('recommendations-view');
const searchInput = document.getElementById('searchInput');
const toastContainer = document.getElementById('toast-container');
const pageTitle = document.getElementById('page-title');

// Lists mapping
const lists = {
    todo: document.getElementById('list-todo'),
    inprogress: document.getElementById('list-inprogress'),
    completed: document.getElementById('list-completed')
};

// Counts mapping
const counts = {
    todo: document.getElementById('count-todo'),
    inprogress: document.getElementById('count-inprogress'),
    completed: document.getElementById('count-completed')
};

function init() {
    renderItems();
    setupEventListeners();
    
    // Add some dummy data if completely empty
    if(items.length === 0) {
        showToast('Kültürİzi platformuna hoş geldiniz!', 'fa-hand-wave');
    }
}

function setupEventListeners() {
    addBtn.addEventListener('click', () => openModal());
    
    closeBtn.addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => {
        if(e.target === modal) closeModal();
    });
    
    itemForm.addEventListener('submit', handleSubmit);
    
    document.getElementById('item-status').addEventListener('change', (e) => {
        const ratingGroup = document.getElementById('rating-group');
        if(e.target.value === 'completed') {
            ratingGroup.style.display = 'block';
        } else {
            ratingGroup.style.display = 'none';
        }
    });

    // Navigation
    document.querySelectorAll('.nav-item').forEach(nav => {
        nav.addEventListener('click', (e) => {
            e.preventDefault();
            document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
            nav.classList.add('active');
            
            const target = nav.dataset.target;
            currentFilter = target;
            
            if (target === 'recommendations') {
                boardsContainer.style.display = 'none';
                recommendationsView.style.display = 'block';
                document.querySelector('.top-bar').style.display = 'none';
                generateRecommendations();
            } else {
                boardsContainer.style.display = 'flex';
                recommendationsView.style.display = 'none';
                document.querySelector('.top-bar').style.display = 'flex';
                
                if (target === 'dashboard') {
                    pageTitle.innerText = 'Tüm Eserler';
                } else if (target === 'books') {
                    pageTitle.innerText = 'Kitaplarım';
                } else if (target === 'movies') {
                    pageTitle.innerText = 'Filmlerim';
                }
                
                renderItems();
            }
        });
    });

    searchInput.addEventListener('input', (e) => {
        renderItems(e.target.value);
    });
}

function showToast(message, iconClass = 'fa-check-circle') {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.innerHTML = `<i class="fa-solid ${iconClass}"></i> <span>${message}</span>`;
    
    toastContainer.appendChild(toast);
    
    // Trigger animation
    setTimeout(() => {
        toast.classList.add('show');
    }, 10);
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 400);
    }, 3000);
}

function openModal(item = null) {
    modal.classList.add('active');
    
    if (item) {
        editingId = item.id;
        document.getElementById('modal-title').innerText = 'Eseri Düzenle';
        document.getElementById('item-title').value = item.title;
        document.getElementById('item-type').value = item.type;
        document.getElementById('item-status').value = item.status;
        document.getElementById('item-notes').value = item.notes || '';
        
        const ratingGroup = document.getElementById('rating-group');
        if (item.status === 'completed') {
            ratingGroup.style.display = 'block';
            if (item.rating) {
                document.getElementById(`star${item.rating}`).checked = true;
            }
        } else {
            ratingGroup.style.display = 'none';
            // uncheck stars
            document.querySelectorAll('input[name="rating"]').forEach(rb => rb.checked = false);
        }
    } else {
        editingId = null;
        document.getElementById('modal-title').innerText = 'Yeni Eser Ekle';
        itemForm.reset();
        document.getElementById('rating-group').style.display = 'none';
        document.querySelectorAll('input[name="rating"]').forEach(rb => rb.checked = false);
    }
}

function closeModal() {
    modal.classList.remove('active');
    setTimeout(() => itemForm.reset(), 300);
}

function handleSubmit(e) {
    e.preventDefault();
    
    const title = document.getElementById('item-title').value;
    const type = document.getElementById('item-type').value;
    const status = document.getElementById('item-status').value;
    const notes = document.getElementById('item-notes').value;
    
    let rating = null;
    if (status === 'completed') {
        const selectedStar = document.querySelector('input[name="rating"]:checked');
        if (selectedStar) rating = selectedStar.value;
    }

    if (editingId) {
        items = items.map(item => item.id === editingId ? { ...item, title, type, status, notes, rating } : item);
        showToast('Eser başarıyla güncellendi!');
    } else {
        const newItem = {
            id: Date.now().toString(),
            title,
            type,
            status,
            notes,
            rating,
            dateAdded: new Date().toISOString()
        };
        items.push(newItem);
        showToast('Yeni eser kaydedildi!');
    }

    saveAndRender();
    closeModal();
}

// Attach globally for inline event listeners
window.deleteItem = function(id) {
    if(confirm('Bu eseri tamamen silmek istediğinizden emin misiniz?')) {
        items = items.filter(item => item.id !== id);
        saveAndRender();
        showToast('Eser silindi.', 'fa-trash');
    }
}

window.editItem = function(id) {
    const item = items.find(i => i.id === id);
    if(item) openModal(item);
}

window.moveItem = function(id, direction) {
    const item = items.find(i => i.id === id);
    if (!item) return;
    
    const statuses = ['todo', 'inprogress', 'completed'];
    const currentIndex = statuses.indexOf(item.status);
    
    if (direction === 'next' && currentIndex < 2) {
        item.status = statuses[currentIndex + 1];
    } else if (direction === 'prev' && currentIndex > 0) {
        item.status = statuses[currentIndex - 1];
    }
    
    if (item.status !== 'completed') {
        item.rating = null;
    } else if (item.status === 'completed' && !item.rating) {
        // Otomatik tamamlandıya geçerken puan almak için modalı aç
        editItem(id);
        showToast('Lütfen eseri puanlayın', 'fa-star');
        return;
    }
    
    saveAndRender();
}

function saveAndRender() {
    localStorage.setItem('kulturizi_items', JSON.stringify(items));
    renderItems(searchInput.value);
}

function renderItems(searchQuery = '') {
    // Clear lists
    Object.values(lists).forEach(list => list.innerHTML = '');
    let countsData = { todo: 0, inprogress: 0, completed: 0 };

    let filteredItems = items;
    
    // View Filter
    if (currentFilter === 'books') {
        filteredItems = filteredItems.filter(i => i.type === 'book');
    } else if (currentFilter === 'movies') {
        filteredItems = filteredItems.filter(i => i.type === 'movie');
    }

    // Search Filter
    if (searchQuery) {
        filteredItems = filteredItems.filter(i => 
            i.title.toLowerCase().includes(searchQuery.toLowerCase()) || 
            (i.notes && i.notes.toLowerCase().includes(searchQuery.toLowerCase()))
        );
    }

    filteredItems.forEach(item => {
        const card = document.createElement('div');
        card.className = `card ${item.status}`;
        
        let starsHtml = '';
        if (item.status === 'completed' && item.rating) {
            starsHtml = `<div class="stars">${'<i class="fa-solid fa-star"></i>'.repeat(item.rating)}${'<i class="fa-regular fa-star"></i>'.repeat(5 - item.rating)}</div>`;
        } else {
            starsHtml = `<div></div>`; // Empty filler for flex
        }

        const typeIcon = item.type === 'book' ? 'fa-book' : 'fa-film';
        const typeLabel = item.type === 'book' ? 'Kitap' : 'Film';

        card.innerHTML = `
            <div class="card-header">
                <span class="badge ${item.type}"><i class="fa-solid ${typeIcon}"></i> ${typeLabel}</span>
                <div class="actions">
                    ${item.status !== 'todo' ? `<i class="fa-solid fa-arrow-left" onclick="moveItem('${item.id}', 'prev')" title="Geri Al"></i>` : ''}
                    ${item.status !== 'completed' ? `<i class="fa-solid fa-arrow-right" onclick="moveItem('${item.id}', 'next')" title="İleri Taşı"></i>` : ''}
                </div>
            </div>
            <h4 class="card-title">${item.title}</h4>
            ${item.notes ? `<p class="card-notes">${item.notes}</p>` : ''}
            <div class="card-footer">
                ${starsHtml}
                <div class="actions">
                    <i class="fa-solid fa-pen" onclick="editItem('${item.id}')" title="Düzenle"></i>
                    <i class="fa-solid fa-trash" onclick="deleteItem('${item.id}')" title="Sil"></i>
                </div>
            </div>
        `;
        
        lists[item.status].appendChild(card);
        countsData[item.status]++;
    });

    // Update counts
    Object.keys(counts).forEach(key => {
        counts[key].innerText = countsData[key];
    });
}

function generateRecommendations() {
    const aiContainer = document.getElementById('ai-recommendations');
    aiContainer.innerHTML = '';
    
    // Simple intelligence setup
    const likedMovies = items.filter(i => i.type === 'movie' && i.status === 'completed' && i.rating >= 4).length;
    const likedBooks = items.filter(i => i.type === 'book' && i.status === 'completed' && i.rating >= 4).length;
    
    let recommendations = [];
    
    // Avoid suggesting items the user already has
    const userTitles = items.map(i => i.title.toLowerCase());
    const availableDb = aiDatabase.filter(d => !userTitles.includes(d.title.toLowerCase()));
    
    if (availableDb.length === 0) {
        aiContainer.innerHTML = '<p style="text-align:center;width:100%;color:var(--text-muted);">Sistemimizde size önerebileceğimiz yeni kayıt kalmadı, yakında eklenecek!</p>';
        return;
    }

    if (likedMovies > likedBooks) {
        recommendations = availableDb.filter(d => d.type === 'movie').slice(0, 3);
        const aBook = availableDb.find(d => d.type === 'book');
        if(aBook) recommendations.push(aBook);
    } else if (likedBooks > likedMovies) {
        recommendations = availableDb.filter(d => d.type === 'book').slice(0, 3);
        const aMovie = availableDb.find(d => d.type === 'movie');
        if(aMovie) recommendations.push(aMovie);
    } else {
        recommendations = availableDb.slice(0, 4);
    }
    
    // Randomize
    recommendations = recommendations.sort(() => 0.5 - Math.random());

    if (items.length === 0) {
        recommendations = availableDb.slice(0, 4);
    }

    recommendations.forEach(rec => {
        const typeIcon = rec.type === 'book' ? 'fa-book' : 'fa-film';
        const typeLabel = rec.type === 'book' ? 'Kitap' : 'Film';
        
        // Use a generic style class, todo looks good
        const card = document.createElement('div');
        card.className = `card ${rec.type === 'book' ? 'todo' : 'inprogress'}`;
        
        card.innerHTML = `
            <div class="card-header">
                <span class="badge ${rec.type}"><i class="fa-solid ${typeIcon}"></i> ${typeLabel}</span>
                <button class="add-to-list-btn" onclick="addRecommended('${rec.title}', '${rec.type}')"><i class="fa-solid fa-plus"></i> Listeye Ekle</button>
            </div>
            <h4 class="card-title">${rec.title}</h4>
            <p class="card-notes" style="color: #cbd5e1; font-weight: 500; margin-bottom: 0.5rem;"><i class="fa-solid fa-bolt" style="color:#facc15"></i> ${rec.reason}</p>
            <p class="card-notes">${rec.desc}</p>
        `;
        aiContainer.appendChild(card);
    });
}

window.addRecommended = function(title, type) {
    const newItem = {
        id: Date.now().toString(),
        title: title,
        type: type,
        status: 'todo',
        notes: 'Yapay zeka önerisi.',
        rating: null,
        dateAdded: new Date().toISOString()
    };
    items.push(newItem);
    saveAndRender();
    showToast(`"${title}" listeye eklendi!`);
    
    // Regenerate to not show it again if we keep adding
    setTimeout(() => {
        generateRecommendations();
    }, 500);
}

// Start
init();
