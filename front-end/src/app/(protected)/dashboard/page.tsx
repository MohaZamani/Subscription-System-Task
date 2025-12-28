'use client';

import { useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';
import { useAuth } from '@/context/AuthContext';
import { useSubscription } from '@/hooks/useSubscription';
import styles from './dashboard.module.css';

type PlanType = 'none' | 'basic' | 'pro' | null;

function formatCurrency(cents: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(cents / 100);
}

function PlanCard({
  plan,
  price,
  currentPlan,
  isActive,
  onSelect,
  isLoading,
  isDisabled,
}: {
  plan: 'basic' | 'pro';
  price: number;
  currentPlan: PlanType;
  isActive: boolean;
  onSelect: () => void;
  isLoading: boolean;
  isDisabled: boolean;
}) {
  const isCurrent = currentPlan === plan;
  const isUpgrade = plan === 'pro' && currentPlan === 'basic';
  const isDowngrade = plan === 'basic' && currentPlan === 'pro';

  return (
    <div className={`${styles.planCard} ${plan === 'pro' ? styles.planCardPro : ''} ${isCurrent ? styles.planCardCurrent : ''}`}>
      {plan === 'pro' && <div className={styles.planBadge}>Most Popular</div>}
      {isCurrent && <div className={styles.currentBadge}>Current Plan</div>}
      
      <h3 className={styles.planName}>{plan === 'basic' ? 'Basic' : 'Pro'}</h3>
      <div className={styles.planPrice}>
        <span className={styles.planAmount}>${price}</span>
        <span className={styles.planPeriod}>/month</span>
      </div>

      <ul className={styles.planFeatures}>
        {plan === 'basic' ? (
          <>
            <li>Up to 1,000 subscribers</li>
            <li>Basic analytics</li>
            <li>Email support</li>
            <li>API access</li>
          </>
        ) : (
          <>
            <li>Unlimited subscribers</li>
            <li>Advanced analytics</li>
            <li>Priority support</li>
            <li>API access</li>
            <li>Custom integrations</li>
            <li>Team collaboration</li>
          </>
        )}
      </ul>

      {isCurrent ? (
        <button className={`btn btn-secondary ${styles.planBtn}`} disabled>
          Current Plan
        </button>
      ) : isActive ? (
        <button
          className={`btn ${isUpgrade ? 'btn-primary' : 'btn-secondary'} ${styles.planBtn}`}
          onClick={onSelect}
          disabled={isDisabled}
        >
          {isLoading ? (
            <div className="loading-spinner" />
          ) : isUpgrade ? (
            'Upgrade to Pro'
          ) : isDowngrade ? (
            'Downgrade to Basic'
          ) : (
            `Get ${plan === 'basic' ? 'Basic' : 'Pro'}`
          )}
        </button>
      ) : (
        <button
          className={`btn btn-primary ${styles.planBtn}`}
          onClick={onSelect}
          disabled={isDisabled}
        >
          {isLoading ? <div className="loading-spinner" /> : 'Subscribe'}
        </button>
      )}
    </div>
  );
}

export default function DashboardPage() {
  const searchParams = useSearchParams();
  const { user, refreshUser } = useAuth();
  const { subscribe, changePlan, cancelSubscription, openBillingPortal, isLoading, error } = useSubscription();
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [changingPlan, setChangingPlan] = useState<'basic' | 'pro' | null>(null);

  useEffect(() => {
    if (searchParams.get('success') === 'true') {
      setMessage({ type: 'success', text: 'Subscription activated successfully!' });
      refreshUser();
    } else if (searchParams.get('canceled') === 'true') {
      setMessage({ type: 'error', text: 'Subscription checkout was canceled.' });
    }
  }, [searchParams, refreshUser]);

  const handlePlanSelect = async (plan: 'basic' | 'pro') => {
    setMessage(null);
    setChangingPlan(plan);
    
    try {
      if (user?.subscription_status === 'active' && user.current_plan) {
        await changePlan(plan);
        setMessage({ type: 'success', text: `Successfully changed to ${plan} plan!` });
      } else {
        await subscribe(plan);
      }
    } catch (err) {
      setMessage({ type: 'error', text: err instanceof Error ? err.message : 'Failed to update plan' });
    } finally {
      setChangingPlan(null);
    }
  };

  const handleCancel = async () => {
    if (!confirm('Are you sure you want to cancel your subscription?')) return;
    
    setMessage(null);
    try {
      await cancelSubscription();
      setMessage({ type: 'success', text: 'Subscription canceled successfully.' });
    } catch (err) {
      setMessage({ type: 'error', text: err instanceof Error ? err.message : 'Failed to cancel' });
    }
  };

  const isActive = user?.subscription_status === 'active';

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <div>
          <h1 className={styles.title}>Dashboard</h1>
          <p className={styles.subtitle}>Manage your subscription and billing</p>
        </div>
      </header>

      {(message || error) && (
        <div className={`${message?.type === 'success' ? 'success-message' : 'error-message'} ${styles.alert}`}>
          {message?.text || error}
        </div>
      )}

      <div className={styles.statsGrid}>
        <div className={`${styles.statCard} animate-fade-in`}>
          <div className={styles.statHeader}>
            <span className={styles.statIcon}>📊</span>
            <span className="stat-label">Current Plan</span>
          </div>
          <div className="stat-value">
            {user?.current_plan && user.current_plan !== 'none' ? (
              <span className={user.current_plan === 'pro' ? styles.proPlan : styles.basicPlan}>
                {user.current_plan.charAt(0).toUpperCase() + user.current_plan.slice(1)}
              </span>
            ) : (
              <span className={styles.noPlan}>None</span>
            )}
          </div>
        </div>

        <div className={`${styles.statCard} animate-fade-in delay-100`}>
          <div className={styles.statHeader}>
            <span className={styles.statIcon}>💰</span>
            <span className="stat-label">Lifetime Spend</span>
          </div>
          <div className="stat-value gradient-text">
            {formatCurrency(user?.total_amount_paid || 0)}
          </div>
          <p className={styles.statNote}>Total amount paid</p>
        </div>

        <div className={`${styles.statCard} animate-fade-in delay-200`}>
          <div className={styles.statHeader}>
            <span className={styles.statIcon}>⚡</span>
            <span className="stat-label">Account Status</span>
          </div>
          <div className="stat-value">
            <span className={isActive ? styles.statusActive : styles.statusInactive}>
              {isActive ? 'Active' : 'Inactive'}
            </span>
          </div>
          {isActive && (
            <button onClick={openBillingPortal} className={`btn btn-ghost ${styles.portalBtn}`}>
              Manage Billing →
            </button>
          )}
        </div>
      </div>

      <section className={styles.plansSection}>
        <h2 className={styles.sectionTitle}>
          {isActive ? 'Change Your Plan' : 'Choose Your Plan'}
        </h2>
        
        <div className={styles.plansGrid}>
          <PlanCard
            plan="basic"
            price={10}
            currentPlan={user?.current_plan || null}
            isActive={isActive}
            onSelect={() => handlePlanSelect('basic')}
            isLoading={changingPlan === 'basic'}
            isDisabled={changingPlan !== null || isLoading}
          />
          <PlanCard
            plan="pro"
            price={20}
            currentPlan={user?.current_plan || null}
            isActive={isActive}
            onSelect={() => handlePlanSelect('pro')}
            isLoading={changingPlan === 'pro'}
            isDisabled={changingPlan !== null || isLoading}
          />
        </div>
      </section>

      {isActive && (
        <section className={styles.dangerZone}>
          <h3 className={styles.dangerTitle}>Danger Zone</h3>
          <p className={styles.dangerText}>
            Cancel your subscription. You will lose access to premium features at the end of your billing period.
          </p>
          <button onClick={handleCancel} className="btn btn-danger" disabled={isLoading}>
            Cancel Subscription
          </button>
        </section>
      )}
    </div>
  );
}

