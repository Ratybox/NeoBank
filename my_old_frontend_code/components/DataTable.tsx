"use client";

import React from "react";

interface ForestryData {
    Region: string;
    Year: string;
    ForestCover_Ha: string;
    Reforestation_Ha: string;
    Deforestation_Ha: string;
    [key: string]: string; // Allow dynamic access
}

interface DataTableProps {
    data: ForestryData[];
}

const DataTable = ({ data }: DataTableProps) => {
    if (!data || data.length === 0) {
        return <div className="p-4 text-center text-gray-500">No data available</div>;
    }

    const headers = Object.keys(data[0]);

    return (
        <div className="overflow-x-auto rounded-lg border border-gray-200 shadow-sm dark:border-zinc-800">
            <table className="w-full text-left text-sm text-gray-500 dark:text-gray-400">
                <thead className="bg-gray-50 text-xs uppercase text-gray-700 dark:bg-zinc-900 dark:text-gray-400">
                    <tr>
                        {headers.map((header) => (
                            <th key={header} scope="col" className="px-6 py-3">
                                {header}
                            </th>
                        ))}
                    </tr>
                </thead>
                <tbody>
                    {data.map((row, index) => (
                        <tr
                            key={index}
                            className="border-b bg-white hover:bg-gray-50 dark:border-zinc-800 dark:bg-black dark:hover:bg-zinc-900"
                        >
                            {headers.map((header, i) => (
                                <td key={i} className="px-6 py-4">
                                    {row[header]}
                                </td>
                            ))}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default DataTable;
