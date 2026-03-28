/**
 * Sistema de Notas - JavaScript Principal
 */

// ===============================================
// SIDEBAR TOGGLE
// ===============================================

document.addEventListener('DOMContentLoaded', function() {
    const sidebar = document.getElementById('sidebar');
    const sidebarToggle = document.getElementById('sidebarToggle');
    const mobileToggle = document.getElementById('mobileToggle');
    
    // Toggle sidebar en desktop
    if (sidebarToggle) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('collapsed');
            document.querySelector('.main-content').classList.toggle('expanded');
        });
    }
    
    // Toggle sidebar en mobile
    if (mobileToggle) {
        mobileToggle.addEventListener('click', function() {
            sidebar.classList.toggle('active');
        });
    }
    
    // Cerrar sidebar al hacer clic fuera (mobile)
    document.addEventListener('click', function(e) {
        if (window.innerWidth <= 1024) {
            if (!sidebar.contains(e.target) && !mobileToggle.contains(e.target)) {
                sidebar.classList.remove('active');
            }
        }
    });
});


// ===============================================
// TOAST NOTIFICATIONS
// ===============================================

/**
 * Muestra una notificación toast
 * @param {string} message - Mensaje a mostrar
 * @param {string} type - Tipo: success, error, warning
 */
function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    let icon = 'check-circle';
    if (type === 'error') icon = 'times-circle';
    if (type === 'warning') icon = 'exclamation-circle';
    
    toast.innerHTML = `
        <i class="fas fa-${icon}"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    
    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}


// ===============================================
// MODAL UTILITIES
// ===============================================

/**
 * Cierra un modal al hacer clic fuera de él
 */
document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', function(e) {
        if (e.target === this) {
            this.classList.remove('active');
        }
    });
});

/**
 * Cerrar modal con tecla Escape
 */
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal-overlay.active').forEach(modal => {
            modal.classList.remove('active');
        });
    }
});


// ===============================================
// SEARCH FUNCTIONALITY
// ===============================================

const searchInput = document.getElementById('searchInput');
if (searchInput) {
    searchInput.addEventListener('input', function(e) {
        const query = e.target.value.toLowerCase();
        
        // Buscar en tablas
        document.querySelectorAll('.data-table tbody tr').forEach(row => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(query) ? '' : 'none';
        });
        
        // Buscar en cards
        document.querySelectorAll('.student-card, .subject-card').forEach(card => {
            const text = card.textContent.toLowerCase();
            card.style.display = text.includes(query) ? '' : 'none';
        });
    });
}


// ===============================================
// FORMAT UTILITIES
// ===============================================

/**
 * Formatea un número como nota
 * @param {number} value - Valor de la nota
 * @returns {string} Nota formateada
 */
function formatNota(value) {
    return parseFloat(value).toFixed(2);
}

/**
 * Formatea una fecha
 * @param {string} dateString - Fecha en string
 * @returns {string} Fecha formateada
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric'
    });
}


// ===============================================
// ANIMATIONS
// ===============================================

/**
 * Añade animación de entrada a elementos
 */
function animateElements() {
    const elements = document.querySelectorAll('.stat-card, .student-card, .subject-card, .card');
    
    elements.forEach((el, index) => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            el.style.transition = 'all 0.4s ease';
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        }, index * 50);
    });
}

document.addEventListener('DOMContentLoaded', animateElements);


// ===============================================
// CONFIRM DELETE
// ===============================================

/**
 * Muestra un diálogo de confirmación personalizado
 * @param {string} message - Mensaje de confirmación
 * @returns {Promise<boolean>} Resolución del usuario
 */
function confirmDelete(message = '¿Está seguro de eliminar este elemento?') {
    return new Promise((resolve) => {
        const result = confirm(message);
        resolve(result);
    });
}


// ===============================================
// LOADING STATE
// ===============================================

/**
 * Muestra un estado de carga
 * @param {boolean} show - Mostrar u ocultar
 */
function showLoading(show = true) {
    let loader = document.getElementById('globalLoader');
    
    if (!loader && show) {
        loader = document.createElement('div');
        loader.id = 'globalLoader';
        loader.innerHTML = `
            <div style="
                position: fixed;
                inset: 0;
                background: rgba(255,255,255,0.8);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 9999;
            ">
                <div style="
                    width: 48px;
                    height: 48px;
                    border: 4px solid #e2e8f0;
                    border-top-color: #6366f1;
                    border-radius: 50%;
                    animation: spin 1s linear infinite;
                "></div>
            </div>
            <style>
                @keyframes spin {
                    to { transform: rotate(360deg); }
                }
            </style>
        `;
        document.body.appendChild(loader);
    } else if (loader && !show) {
        loader.remove();
    }
}


// ===============================================
// API HELPER
// ===============================================

/**
 * Helper para llamadas a la API
 * @param {string} url - URL del endpoint
 * @param {object} options - Opciones fetch
 * @returns {Promise<object>} Respuesta JSON
 */
async function apiCall(url, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    const mergedOptions = { ...defaultOptions, ...options };
    
    try {
        showLoading(true);
        const response = await fetch(url, mergedOptions);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Error en la solicitud');
        }
        
        return data;
    } catch (error) {
        showToast(error.message, 'error');
        throw error;
    } finally {
        showLoading(false);
    }
}


// ===============================================
// EXPORT DATA (opcional)
// ===============================================

/**
 * Exporta datos a CSV
 * @param {Array} data - Datos a exportar
 * @param {string} filename - Nombre del archivo
 */
function exportToCSV(data, filename = 'export.csv') {
    if (!data.length) {
        showToast('No hay datos para exportar', 'warning');
        return;
    }
    
    const headers = Object.keys(data[0]);
    const csvContent = [
        headers.join(','),
        ...data.map(row => headers.map(h => `"${row[h] || ''}"`).join(','))
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    link.click();
    
    showToast('Archivo exportado correctamente', 'success');
}


console.log('🎓 Sistema de Notas cargado correctamente');