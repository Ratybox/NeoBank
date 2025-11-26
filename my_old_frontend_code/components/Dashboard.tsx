"use client";

import React, { useEffect, useState } from "react";
import Papa from "papaparse";
import { motion } from "framer-motion";
import ForestCoverChart from "./charts/ForestCoverChart";
import ReforestationChart from "./charts/ReforestationChart";
import RegionalDistributionChart from "./charts/RegionalDistributionChart";
import SideBar from "./Sidebar";
import DataTable from "./DataTable";
import { usePathname } from "next/navigation";

interface ForestryData {
  Region: string;
  Year: string;
  ForestCover_Ha: string;
  Reforestation_Ha: string;
  Deforestation_Ha: string;
  [key: string]: string;
}

const Dashboard = () => {
  const [data, setData] = useState<ForestryData[]>([]);
  const [loading, setLoading] = useState(true);
  const pathname = usePathname();

  // Simple client-side routing simulation based on pathname or state if we were using a real router
  // For now, let's assume the Sidebar links might not work with real routing yet, 
  // so we can also use a local state to toggle views if the user stays on the same page.
  // However, the Sidebar uses Link, so it changes the URL. 
  // Since we are in a single page app structure for now, let's just handle the "view" based on the URL segment 
  // or default to charts.

  // Actually, to make it work seamlessly without creating new pages, 
  // let's intercept the view based on the current "active" item in the Sidebar if we could, 
  // but Sidebar uses next/link. 
  // Let's assume for this iteration we render everything in the Dashboard 
  // and maybe toggle visibility based on a local state that mimics the route 
  // OR we can just render the Table below the charts for "Raw csv" if we don't want to implement full routing yet.

  // BUT, the user asked to "add the sidebar". 
  // Let's make the Sidebar functional by checking the pathname.
  // Since we only have one page.tsx, we might need to handle the routing logic here 
  // or create the actual pages. 
  // Creating pages is cleaner. 

  // WAIT, I should probably create the pages corresponding to the sidebar links 
  // to make the Sidebar actually work as expected.
  // The links are: /, /data-representation, /tables, /charts, /raw-csv.

  // However, the user said "add to app the sidebar... leave the feature to see csv in table".
  // Let's implement a "view" state that defaults to 'dashboard' but changes to 'table' 
  // if the user clicks "Raw csv". 
  // Since Sidebar uses Link, it will navigate. 
  // I will create a Layout component or just wrap the content here.

  // Let's stick to a single page for now and maybe just show the table if the user clicks a button, 
  // OR update the Sidebar to use onClick instead of Link for this single-page prototype?
  // No, the Sidebar component I wrote uses Link.

  // Let's just render BOTH for now in the main area, or use tabs.
  // Actually, the prompt implies the "Raw csv" feature is important.

  // Let's modify the Dashboard to handle the "view" state.
  // I'll add a simple toggle or just render the table in a "Data" section.

  const [view, setView] = useState<'charts' | 'table'>('charts');

  useEffect(() => {
    Papa.parse("/forestry_data.csv", {
      download: true,
      header: true,
      complete: (results) => {
        setData(results.data as ForestryData[]);
        setLoading(false);
      },
      error: (error) => {
        console.error("Error parsing CSV:", error);
        setLoading(false);
      },
    });
  }, []);

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="text-xl font-semibold">Loading Dashboard...</div>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen bg-gray-50 dark:bg-zinc-900">
      <SideBar />

      <div className="flex-1 p-8 overflow-y-auto h-screen">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="mb-8 flex justify-between items-center"
        >
          <div>
            <h1 className="text-4xl font-bold text-gray-900 dark:text-white">
              Forestry Dashboard - Algeria
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Visualizing forest cover, reforestation, and regional distribution.
            </p>
          </div>

          {/* Temporary toggle for the view since we don't have real routes for all sidebar items yet */}
          <div className="flex gap-2 bg-white p-1 rounded-lg border border-gray-200 dark:bg-zinc-800 dark:border-zinc-700">
            <button
              onClick={() => setView('charts')}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${view === 'charts'
                  ? "bg-gray-100 text-black dark:bg-zinc-700 dark:text-white"
                  : "text-gray-500 hover:text-black dark:text-gray-400 dark:hover:text-white"
                }`}
            >
              Charts
            </button>
            <button
              onClick={() => setView('table')}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${view === 'table'
                  ? "bg-gray-100 text-black dark:bg-zinc-700 dark:text-white"
                  : "text-gray-500 hover:text-black dark:text-gray-400 dark:hover:text-white"
                }`}
            >
              Raw CSV
            </button>
          </div>
        </motion.div>

        {view === 'charts' ? (
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.2 }}
              className="col-span-1 rounded-xl bg-white p-6 shadow-sm dark:bg-zinc-800 lg:col-span-2"
            >
              <h2 className="mb-4 text-xl font-semibold text-gray-800 dark:text-white">
                Forest Cover Evolution
              </h2>
              <ForestCoverChart data={data} />
            </motion.div>

            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.3 }}
              className="col-span-1 rounded-xl bg-white p-6 shadow-sm dark:bg-zinc-800"
            >
              <h2 className="mb-4 text-xl font-semibold text-gray-800 dark:text-white">
                Regional Distribution (2022)
              </h2>
              <RegionalDistributionChart data={data} />
            </motion.div>

            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.4 }}
              className="col-span-1 rounded-xl bg-white p-6 shadow-sm dark:bg-zinc-800 lg:col-span-3"
            >
              <h2 className="mb-4 text-xl font-semibold text-gray-800 dark:text-white">
                Reforestation vs Deforestation
              </h2>
              <ReforestationChart data={data} />
            </motion.div>
          </div>
        ) : (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="rounded-xl bg-white p-6 shadow-sm dark:bg-zinc-800"
          >
            <h2 className="mb-4 text-xl font-semibold text-gray-800 dark:text-white">
              Raw Data
            </h2>
            <DataTable data={data} />
          </motion.div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
