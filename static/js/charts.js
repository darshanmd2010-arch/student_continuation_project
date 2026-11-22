/**
 * AI-Based Student Continuation Prediction & Counselling System
 * Dynamic Chart Utilities
 */

const AppCharts = {
    colors: {
        navy: '#1a237e',
        purple: '#5e35b1',
        indigo: '#3949ab',
        cyan: '#00bcd4',
        success: '#10b981',
        danger: '#ef4444',
        warning: '#f59e0b',
        palette: [
            '#1a237e', '#5e35b1', '#3949ab', '#7e57c2',
            '#00bcd4', '#10b981', '#f59e0b', '#ec4899', '#6366f1'
        ]
    },

    createBarChart(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;
        return new Chart(ctx, {
            type: 'bar',
            data: data,
            options: Object.assign({
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true }
                }
            }, options)
        });
    },

    createDoughnutChart(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;
        return new Chart(ctx, {
            type: 'doughnut',
            data: data,
            options: Object.assign({
                responsive: true,
                maintainAspectRatio: false,
                cutout: '65%',
                plugins: {
                    legend: { position: 'bottom' }
                }
            }, options)
        });
    }
};

window.AppCharts = AppCharts;
