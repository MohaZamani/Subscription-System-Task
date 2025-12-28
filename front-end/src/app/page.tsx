'use client';

import Link from 'next/link';
import { Header } from '@/components/shared';
import styles from './page.module.css';

export default function Home() {
  return (
    <div className="page-container">
      <Header />
      <main className={styles.main}>
        <section className={styles.hero}>
          <div className={styles.heroContent}>
            <div className={`${styles.badge} animate-fade-in`}>
              <span className={styles.badgeDot} />
              Now with AI-powered analytics
            </div>
            <h1 className={`${styles.title} animate-fade-in delay-100`}>
              Scale your business with <span className="gradient-text">intelligent</span> billing
            </h1>
            <p className={`${styles.subtitle} animate-fade-in delay-200`}>
              The modern subscription platform that grows with you. Simple pricing, powerful features, and analytics that matter.
            </p>
            <div className={`${styles.heroActions} animate-fade-in delay-300`}>
              <Link href="/register" className="btn btn-primary">
                Start Free Trial
                <span>→</span>
              </Link>
              <Link href="/login" className="btn btn-secondary">
                Sign In
              </Link>
            </div>
          </div>

          <div className={`${styles.heroVisual} animate-fade-in delay-400`}>
            <div className={styles.dashboard}>
              <div className={styles.dashboardHeader}>
                <div className={styles.windowControls}>
                  <span />
                  <span />
                  <span />
                </div>
                <span className={styles.dashboardTitle}>Dashboard</span>
              </div>
              <div className={styles.dashboardContent}>
                <div className={styles.statCard}>
                  <span className={styles.statLabel}>Monthly Revenue</span>
                  <span className={styles.statValue}>$24,580</span>
                  <span className={styles.statChange}>+12.5%</span>
                </div>
                <div className={styles.statCard}>
                  <span className={styles.statLabel}>Active Users</span>
                  <span className={styles.statValue}>1,284</span>
                  <span className={styles.statChange}>+8.2%</span>
                </div>
                <div className={styles.chartPlaceholder}>
                  <div className={styles.chartBar} style={{ height: '40%' }} />
                  <div className={styles.chartBar} style={{ height: '65%' }} />
                  <div className={styles.chartBar} style={{ height: '45%' }} />
                  <div className={styles.chartBar} style={{ height: '80%' }} />
                  <div className={styles.chartBar} style={{ height: '55%' }} />
                  <div className={styles.chartBar} style={{ height: '90%' }} />
                  <div className={styles.chartBar} style={{ height: '70%' }} />
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className={styles.pricing}>
          <h2 className={styles.sectionTitle}>Simple, transparent pricing</h2>
          <p className={styles.sectionSubtitle}>Choose the plan that works for you</p>

          <div className={styles.plans}>
            <div className={styles.planCard}>
              <div className={styles.planHeader}>
                <h3 className={styles.planName}>Basic</h3>
                <div className={styles.planPrice}>
                  <span className={styles.planAmount}>$10</span>
                  <span className={styles.planPeriod}>/month</span>
                </div>
              </div>
              <ul className={styles.planFeatures}>
                <li>Up to 1,000 subscribers</li>
                <li>Basic analytics</li>
                <li>Email support</li>
                <li>API access</li>
              </ul>
              <Link href="/register" className={`btn btn-secondary ${styles.planBtn}`}>
                Get Started
              </Link>
            </div>

            <div className={`${styles.planCard} ${styles.planCardPro}`}>
              <div className={styles.planBadge}>Most Popular</div>
              <div className={styles.planHeader}>
                <h3 className={styles.planName}>Pro</h3>
                <div className={styles.planPrice}>
                  <span className={styles.planAmount}>$20</span>
                  <span className={styles.planPeriod}>/month</span>
                </div>
              </div>
              <ul className={styles.planFeatures}>
                <li>Unlimited subscribers</li>
                <li>Advanced analytics</li>
                <li>Priority support</li>
                <li>API access</li>
                <li>Custom integrations</li>
                <li>Team collaboration</li>
              </ul>
              <Link href="/register" className={`btn btn-primary ${styles.planBtn}`}>
                Get Started
              </Link>
            </div>
          </div>
        </section>
    </main>

      <footer className={styles.footer}>
        <div className={styles.footerContent}>
          <div className={styles.footerBrand}>
            <span className={styles.logoIcon}>◆</span>
            <span>Nexus</span>
          </div>
          <p className={styles.footerText}>© 2025 Nexus. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}
