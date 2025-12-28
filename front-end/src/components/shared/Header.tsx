'use client';

import Link from 'next/link';
import { useAuth } from '@/context/AuthContext';
import styles from './Header.module.css';

export function Header() {
  const { isAuthenticated, user, logout, isLoading } = useAuth();

  return (
    <header className={styles.header}>
      <div className={styles.container}>
        <Link href="/" className={styles.logo}>
          <span className={styles.logoIcon}>◆</span>
          <span className={styles.logoText}>Nexus</span>
        </Link>

        <nav className={styles.nav}>
          {isLoading ? (
            <div className="loading-spinner" />
          ) : isAuthenticated ? (
            <>
              <Link href="/dashboard" className={styles.navLink}>
                Dashboard
              </Link>
              <Link href="/premium" className={styles.navLink}>
                Premium
              </Link>
              <div className={styles.userSection}>
                <span className={styles.userEmail}>{user?.email}</span>
                <button onClick={logout} className={`btn btn-ghost ${styles.logoutBtn}`}>
                  Sign Out
                </button>
              </div>
            </>
          ) : (
            <>
              <Link href="/login" className={styles.navLink}>
                Sign In
              </Link>
              <Link href="/register" className="btn btn-primary">
                Get Started
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}

