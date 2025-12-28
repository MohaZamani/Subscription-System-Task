'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/context/AuthContext';
import styles from './premium.module.css';

export default function PremiumPage() {
  const router = useRouter();
  const { user, isLoading } = useAuth();
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    if (!isLoading) {
      if (user?.subscription_status !== 'active') {
        router.replace('/dashboard');
      } else {
        setChecking(false);
      }
    }
  }, [user, isLoading, router]);

  if (checking || isLoading) {
    return (
      <div className={styles.loadingContainer}>
        <div className="loading-spinner" style={{ width: 40, height: 40, borderWidth: 3 }} />
        <p>Verifying access...</p>
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <div className={styles.premiumBadge}>
          <span>⭐</span> Premium Access
        </div>
        <h1 className={styles.title}>Welcome to Premium</h1>
        <p className={styles.subtitle}>
          Exclusive features and content for our valued subscribers
        </p>
      </header>

      <div className={styles.featuresGrid}>
        <div className={`${styles.featureCard} animate-fade-in`}>
          <div className={styles.featureIcon}>📈</div>
          <h3 className={styles.featureTitle}>Advanced Analytics</h3>
          <p className={styles.featureDescription}>
            Deep insights into your business metrics with real-time data visualization and custom reports.
          </p>
        </div>

        <div className={`${styles.featureCard} animate-fade-in delay-100`}>
          <div className={styles.featureIcon}>🔗</div>
          <h3 className={styles.featureTitle}>Custom Integrations</h3>
          <p className={styles.featureDescription}>
            Connect with your favorite tools and services through our extensive API and webhooks.
          </p>
        </div>

        <div className={`${styles.featureCard} animate-fade-in delay-200`}>
          <div className={styles.featureIcon}>👥</div>
          <h3 className={styles.featureTitle}>Team Collaboration</h3>
          <p className={styles.featureDescription}>
            Invite team members and collaborate seamlessly with role-based access controls.
          </p>
        </div>

        <div className={`${styles.featureCard} animate-fade-in delay-300`}>
          <div className={styles.featureIcon}>🎯</div>
          <h3 className={styles.featureTitle}>Priority Support</h3>
          <p className={styles.featureDescription}>
            Get dedicated support with faster response times and direct access to our team.
          </p>
        </div>
      </div>

      <section className={styles.exclusiveSection}>
        <div className={styles.exclusiveContent}>
          <h2 className={styles.exclusiveTitle}>Exclusive Content</h2>
          <p className={styles.exclusiveText}>
            As a premium member, you have access to exclusive tutorials, webinars, and resources designed to help you maximize your success.
          </p>
          
          <div className={styles.resourceList}>
            <div className={styles.resourceItem}>
              <span className={styles.resourceIcon}>📹</span>
              <div>
                <h4>Masterclass Series</h4>
                <p>In-depth video tutorials from industry experts</p>
              </div>
            </div>
            <div className={styles.resourceItem}>
              <span className={styles.resourceIcon}>📚</span>
              <div>
                <h4>Premium Templates</h4>
                <p>Professional templates to accelerate your workflow</p>
              </div>
            </div>
            <div className={styles.resourceItem}>
              <span className={styles.resourceIcon}>🎙️</span>
              <div>
                <h4>Monthly Webinars</h4>
                <p>Live sessions with Q&A from our team</p>
              </div>
            </div>
          </div>
        </div>

        <div className={styles.planInfo}>
          <div className={styles.currentPlanCard}>
            <span className={styles.planLabel}>Your Plan</span>
            <span className={styles.planName}>
              {user?.current_plan === 'pro' ? 'Pro' : 'Basic'}
            </span>
            <div className={`badge ${user?.current_plan === 'pro' ? 'badge-pro' : 'badge-basic'}`}>
              Active
            </div>
            <Link href="/dashboard" className={`btn btn-secondary ${styles.manageBtn}`}>
              Manage Subscription
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}

