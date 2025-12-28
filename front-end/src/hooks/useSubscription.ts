'use client';

import { useState, useCallback } from 'react';
import { subscriptionApi, SubscriptionDetails } from '@/lib/api';
import { tokenStorage } from '@/lib/tokens';
import { useAuth } from '@/context/AuthContext';

export function useSubscription() {
  const { refreshUser } = useAuth();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [details, setDetails] = useState<SubscriptionDetails | null>(null);

  const getToken = () => {
    const token = tokenStorage.getAccessToken();
    if (!token) throw new Error('Not authenticated');
    return token;
  };

  const subscribe = useCallback(async (plan: 'basic' | 'pro') => {
    setIsLoading(true);
    setError(null);
    try {
      const token = getToken();
      const successUrl = `${window.location.origin}/dashboard?success=true`;
      const cancelUrl = `${window.location.origin}/dashboard?canceled=true`;
      const session = await subscriptionApi.createCheckout(token, plan, successUrl, cancelUrl);
      window.location.href = session.checkout_url;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create checkout');
      setIsLoading(false);
    }
  }, []);

  const changePlan = useCallback(async (newPlan: 'basic' | 'pro') => {
    setIsLoading(true);
    setError(null);
    try {
      const token = getToken();
      await subscriptionApi.changePlan(token, newPlan);
      await refreshUser();
      setIsLoading(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to change plan');
      setIsLoading(false);
      throw err;
    }
  }, [refreshUser]);

  const cancelSubscription = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const token = getToken();
      await subscriptionApi.cancel(token);
      await refreshUser();
      setIsLoading(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to cancel subscription');
      setIsLoading(false);
      throw err;
    }
  }, [refreshUser]);

  const fetchDetails = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const token = getToken();
      const data = await subscriptionApi.getDetails(token);
      setDetails(data);
      setIsLoading(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch details');
      setIsLoading(false);
    }
  }, []);

  const openBillingPortal = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const token = getToken();
      const returnUrl = `${window.location.origin}/dashboard`;
      const session = await subscriptionApi.getBillingPortal(token, returnUrl);
      window.location.href = session.url;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to open billing portal');
      setIsLoading(false);
    }
  }, []);

  return {
    isLoading,
    error,
    details,
    subscribe,
    changePlan,
    cancelSubscription,
    fetchDetails,
    openBillingPortal,
  };
}

