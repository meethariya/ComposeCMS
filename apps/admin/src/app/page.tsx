'use client';

import { Button } from '@mui/material';
import Link from 'next/link';

export default function Home() {
  return (
    <Button component={Link} href="/content-editor" variant="contained">
      Open Content
    </Button>
  );
}
