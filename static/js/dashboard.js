// Dashboard analytics charts using Chart.js

document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    
    // Redraw charts on theme change for optimal styling
    window.addEventListener('themeChanged', () => {
        initCharts();
    });
});

let charts = {};

function initCharts() {
    // Destroy existing charts to prevent rendering overlays on theme changes
    Object.keys(charts).forEach(key => {
        if (charts[key]) {
            charts[key].destroy();
        }
    });

    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    
    // Theme-dependent colors
    const gridColor = isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(0, 0, 0, 0.06)';
    const textColor = isDark ? '#94a3b8' : '#475569';
    const accentColor = isDark ? '#00f0ff' : '#3b82f6';
    const accentSecondary = isDark ? '#8b5cf6' : '#6366f1';

    // 1. Admin Attendance Statistics Chart (Pie Chart)
    const adminAttendanceCanvas = document.getElementById('adminAttendanceChart');
    if (adminAttendanceCanvas) {
        const present = parseFloat(adminAttendanceCanvas.dataset.present || '0');
        const absent = parseFloat(adminAttendanceCanvas.dataset.absent || '0');
        
        const ctx = adminAttendanceCanvas.getContext('2d');
        charts.adminAttendance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Present', 'Absent'],
                datasets: [{
                    data: [present, absent],
                    backgroundColor: ['#10b981', '#ef4444'],
                    borderWidth: 1,
                    borderColor: isDark ? '#090d16' : '#f8fafc'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: textColor, font: { family: 'Inter' } }
                    }
                },
                cutout: '70%'
            }
        });
    }

    // 2. Admin Grade Distribution Chart (Bar Chart)
    const adminGradesCanvas = document.getElementById('adminGradesChart');
    if (adminGradesCanvas) {
        const gradeRanges = JSON.parse(adminGradesCanvas.dataset.ranges || '[]');
        const gradeCounts = JSON.parse(adminGradesCanvas.dataset.counts || '[]');
        
        const ctx = adminGradesCanvas.getContext('2d');
        charts.adminGrades = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: gradeRanges,
                datasets: [{
                    label: 'Number of Students',
                    data: gradeCounts,
                    backgroundColor: accentColor,
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        grid: { drawOnChartArea: false },
                        ticks: { color: textColor }
                    },
                    y: {
                        grid: { color: gridColor },
                        ticks: { color: textColor, stepSize: 1 }
                    }
                }
            }
        });
    }

    // 3. Student Attendance Chart (Doughnut Chart)
    const studentAttendanceCanvas = document.getElementById('studentAttendanceChart');
    if (studentAttendanceCanvas) {
        const attendance = parseFloat(studentAttendanceCanvas.dataset.attendance || '100');
        const absent = 100 - attendance;
        
        const ctx = studentAttendanceCanvas.getContext('2d');
        charts.studentAttendance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Present %', 'Absent %'],
                datasets: [{
                    data: [attendance, absent],
                    backgroundColor: [accentColor, 'rgba(239, 68, 68, 0.2)'],
                    borderWidth: 1,
                    borderColor: isDark ? '#090d16' : '#f8fafc'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: textColor, font: { family: 'Inter' } }
                    }
                },
                cutout: '70%'
            }
        });
    }

    // 4. Student Performance Over Time Chart (Line Chart)
    const studentPerformanceCanvas = document.getElementById('studentPerformanceChart');
    if (studentPerformanceCanvas) {
        const labels = JSON.parse(studentPerformanceCanvas.dataset.labels || '[]');
        const marks = JSON.parse(studentPerformanceCanvas.dataset.marks || '[]');
        const averages = JSON.parse(studentPerformanceCanvas.dataset.averages || '[]');
        
        const ctx = studentPerformanceCanvas.getContext('2d');
        charts.studentPerformance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'My Score',
                        data: marks,
                        borderColor: accentColor,
                        backgroundColor: 'transparent',
                        tension: 0.3,
                        borderWidth: 2,
                        pointBackgroundColor: accentColor
                    },
                    {
                        label: 'Class Average',
                        data: averages,
                        borderColor: accentSecondary,
                        backgroundColor: 'transparent',
                        tension: 0.3,
                        borderWidth: 2,
                        borderDash: [5, 5],
                        pointBackgroundColor: accentSecondary
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: textColor }
                    }
                },
                scales: {
                    x: {
                        grid: { drawOnChartArea: false },
                        ticks: { color: textColor }
                    },
                    y: {
                        grid: { color: gridColor },
                        ticks: { color: textColor },
                        min: 0,
                        max: 100
                    }
                }
            }
        });
    }
}
