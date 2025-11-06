'use client';

import clsx from 'clsx';
import { useMemo } from 'react';
import type { ReviewStatus } from '@/lib/types';
import { titleCase } from '@/lib/utils';

const STATUS_ICONS: Record<ReviewStatus, string> = {
  approved: '✅',
  needs_revision: '⚠️',
  in_progress: '🛠️',
  not_started: '⏳'
};

interface Props {
  status: ReviewStatus;
  label?: string;
}

export default function StatusBadge({ status, label }: Props) {
  const text = useMemo(() => label ?? titleCase(status), [label, status]);

  return (
    <span className={clsx('badge')} data-status={status}>
      <span aria-hidden>{STATUS_ICONS[status]}</span>
      {text}
    </span>
  );
}
