'use client';

import { useAuthStore } from '@/store/authStore';
import ClientDashboard from '@/components/dashboards/ClientDashboard';
import BankerDashboard from '@/components/dashboards/BankerDashboard';
import AdminDashboard from '@/components/dashboards/AdminDashboard';

export default function DashboardPage() {
  const { user } = useAuthStore();

  if (!user) return null;

  switch (user.user_type) {
    case 'client':
      return <ClientDashboard />;
    case 'banquier':
      return <BankerDashboard />;
    case 'admin':
      return <AdminDashboard />;
    default:
      return <ClientDashboard />;
  }
}
