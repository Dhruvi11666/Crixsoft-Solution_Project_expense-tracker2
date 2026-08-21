document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".auto-dismiss").forEach((alertEl) => {
        setTimeout(() => {
            const alert = bootstrap.Alert.getOrCreateInstance(alertEl);
            alert.close();
        }, 4000);
    });

    document.querySelectorAll("form[data-confirm]").forEach((form) => {
        form.addEventListener("submit", (event) => {
            const message = form.getAttribute("data-confirm");
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    if (window.chartData && typeof Chart !== "undefined") {
        const palette = [
            "#1a7a6d",
            "#0f3d5e",
            "#d97706",
            "#be3a5e",
            "#4b6278",
            "#2a9d8f",
            "#7c6a0a",
            "#3d5a80",
            "#8d99ae",
        ];

        const categoryCanvas = document.getElementById("categoryChart");
        if (categoryCanvas && window.chartData.categoryValues.length) {
            new Chart(categoryCanvas, {
                type: "doughnut",
                data: {
                    labels: window.chartData.categoryLabels,
                    datasets: [
                        {
                            data: window.chartData.categoryValues,
                            backgroundColor: palette,
                        },
                    ],
                },
                options: {
                    plugins: {
                        legend: { position: "bottom" },
                    },
                },
            });
        }

        const monthlyCanvas = document.getElementById("monthlyChart");
        if (monthlyCanvas) {
            new Chart(monthlyCanvas, {
                type: "bar",
                data: {
                    labels: window.chartData.monthLabels,
                    datasets: [
                        {
                            label: "Spending (₹)",
                            data: window.chartData.monthValues,
                            backgroundColor: "#1a7a6d",
                            borderRadius: 6,
                        },
                    ],
                },
                options: {
                    scales: {
                        y: { beginAtZero: true },
                    },
                    plugins: {
                        legend: { display: false },
                    },
                },
            });
        }
    }
});
