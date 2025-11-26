"use client";

import React from "react";
import { Bar } from "react-chartjs-2";
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend,
} from "chart.js";

ChartJS.register(
    CategoryScale,
    LinearScale,
    BarElement,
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

const ReforestationChart = ({ data }: { data: ForestryData[] }) => {
    const years = Array.from(new Set(data.map((d) => d.Year))).sort();

    const reforestationByYear = years.map((year) => {
        return data
            .filter((d) => d.Year === year)
            .reduce((acc, curr) => acc + parseInt(curr.Reforestation_Ha || "0"), 0);
    });

    const deforestationByYear = years.map((year) => {
        return data
            .filter((d) => d.Year === year)
            .reduce((acc, curr) => acc + parseInt(curr.Deforestation_Ha || "0"), 0);
    });

    const chartData = {
        labels: years,
        datasets: [
            {
                label: "Reforestation (Ha)",
                data: reforestationByYear,
                backgroundColor: "rgba(34, 197, 94, 0.7)",
            },
            {
                label: "Deforestation (Ha)",
                data: deforestationByYear,
                backgroundColor: "rgba(239, 68, 68, 0.7)",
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

    return <Bar options={options} data={chartData} />;
};

export default ReforestationChart;
