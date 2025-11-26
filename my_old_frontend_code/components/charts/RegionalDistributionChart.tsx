"use client";

import React from "react";
import { Doughnut } from "react-chartjs-2";
import {
    Chart as ChartJS,
    ArcElement,
    Tooltip,
    Legend,
} from "chart.js";

ChartJS.register(ArcElement, Tooltip, Legend);

interface ForestryData {
    Region: string;
    Year: string;
    ForestCover_Ha: string;
    Reforestation_Ha: string;
    Deforestation_Ha: string;
}

const RegionalDistributionChart = ({ data }: { data: ForestryData[] }) => {
    // Filter for the latest year (2022)
    const latestYear = "2022";
    const latestData = data.filter((d) => d.Year === latestYear);

    const regions = latestData.map((d) => d.Region);
    const forestCover = latestData.map((d) => parseInt(d.ForestCover_Ha || "0"));

    const chartData = {
        labels: regions,
        datasets: [
            {
                label: "Forest Cover (Ha)",
                data: forestCover,
                backgroundColor: [
                    "rgba(255, 99, 132, 0.7)",
                    "rgba(54, 162, 235, 0.7)",
                    "rgba(255, 206, 86, 0.7)",
                    "rgba(75, 192, 192, 0.7)",
                    "rgba(153, 102, 255, 0.7)",
                    "rgba(255, 159, 64, 0.7)",
                    "rgba(199, 199, 199, 0.7)",
                    "rgba(83, 102, 255, 0.7)",
                    "rgba(40, 159, 64, 0.7)",
                ],
                borderWidth: 1,
            },
        ],
    };

    const options = {
        responsive: true,
        plugins: {
            legend: {
                position: "right" as const,
            },
        },
    };

    return <Doughnut options={options} data={chartData} />;
};

export default RegionalDistributionChart;
