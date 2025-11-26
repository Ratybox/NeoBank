"use client";

import React from "react";
import { Line } from "react-chartjs-2";
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
} from "chart.js";

ChartJS.register(
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend
);

interface ForestryData {
    Region: string;
    Year: string;
    ForestCover_Ha: string;
    Reforestation_Ha: string;
    Deforestation_Ha: string;
}

const ForestCoverChart = ({ data }: { data: ForestryData[] }) => {
    // Aggregate data by year
    const years = Array.from(new Set(data.map((d) => d.Year))).sort();
    const forestCoverByYear = years.map((year) => {
        return data
            .filter((d) => d.Year === year)
            .reduce((acc, curr) => acc + parseInt(curr.ForestCover_Ha || "0"), 0);
    });

    const chartData = {
        labels: years,
        datasets: [
            {
                label: "Total Forest Cover (Ha)",
                data: forestCoverByYear,
                borderColor: "rgb(34, 197, 94)",
                backgroundColor: "rgba(34, 197, 94, 0.5)",
                tension: 0.3,
            },
        ],
    };

    const options = {
        responsive: true,
        plugins: {
            legend: {
                position: "top" as const,
            },
        },
    };

    return <Line options={options} data={chartData} />;
};

export default ForestCoverChart;
