'use client';

import DarkModeIcon from '@mui/icons-material/DarkMode';
import LightModeIcon from '@mui/icons-material/LightMode';
import Container from '@mui/material/Container';
import IconButton from '@mui/material/IconButton';
import Image from 'next/image';
import Link from 'next/link';

import { useAppTheme } from '@/contexts/themeContext';
import styles from './Header.module.scss';

export default function Header() {
  const { mode, toggleTheme } = useAppTheme();

  return (
    <Container component={'header'} className={styles.header}>
      <Link href={'/'} className={styles.left_side}>
        <Image
          alt="logo"
          src={mode === 'dark' ? 'logo-dark.svg' : 'logo-light.svg'}
          width={150}
          height={50}
          loading="eager"
          fetchPriority="high"
        />
      </Link>
      <div className={styles.right_side}>
        <IconButton
          onClick={toggleTheme}
          sx={{
            width: 'min-content',
            aspectRatio: 1,
          }}
          aria-label="theme-switcher"
        >
          {mode === 'light' ? <DarkModeIcon /> : <LightModeIcon />}
        </IconButton>
        <Image className={styles.profile} alt="profile" src="/avatar.jpg" height={30} width={30} />
      </div>
    </Container>
  );
}
