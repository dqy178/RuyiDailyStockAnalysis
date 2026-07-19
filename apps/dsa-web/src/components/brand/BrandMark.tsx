import React from 'react';
import { cn } from '../../utils/cn';

type BrandMarkSize = 'sm' | 'md' | 'lg' | 'xl';

type BrandMarkProps = {
  size?: BrandMarkSize;
  showText?: boolean;
  className?: string;
};

const SIZE_MAP: Record<BrandMarkSize, { mark: string; icon: string; text: string; sub: string }> = {
  sm: { mark: 'h-9 w-9 rounded-[1rem]', icon: 'h-[19px] w-[19px]', text: 'text-[0.95rem] leading-none', sub: 'text-[10px]' },
  md: { mark: 'h-10 w-10 rounded-2xl', icon: 'h-5 w-5', text: 'text-sm', sub: 'text-[11px]' },
  lg: { mark: 'h-12 w-12 rounded-2xl', icon: 'h-6 w-6', text: 'text-base', sub: 'text-xs' },
  xl: { mark: 'h-16 w-16 rounded-3xl', icon: 'h-8 w-8', text: 'text-lg', sub: 'text-sm' },
};

export const BrandMark: React.FC<BrandMarkProps> = ({ size = 'md', showText = true, className }) => {
  const s = SIZE_MAP[size];

  return (
    <div className={cn('flex items-center gap-2.5', className)}>
      <div
        className={cn(
          'flex items-center justify-center bg-primary-gradient text-[hsl(var(--primary-foreground))] shadow-[0_12px_28px_var(--nav-brand-shadow)]',
          s.mark,
        )}
      >
        <svg viewBox="0 0 64 64" className={s.icon} aria-hidden="true">
          <defs>
            <linearGradient id="brandGrad" x1="0%" y1="100%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#F59E0B" />
              <stop offset="100%" stopColor="#0D9488" />
            </linearGradient>
          </defs>
          <rect width="64" height="64" rx="14" fill="url(#brandGrad)" />
          <path d="M12 50 L36 24" stroke="white" strokeWidth="6" strokeLinecap="round" />
          <circle cx="42" cy="18" r="9" fill="white" />
        </svg>
      </div>
      {showText ? (
        <div className="min-w-0 flex flex-col justify-center">
          <span className={cn('truncate font-semibold text-foreground', s.text)}>如意金股</span>
          <span className={cn('truncate text-secondary-text', s.sub)}>RuyiDailyStockAnalysis</span>
        </div>
      ) : null}
    </div>
  );
};
