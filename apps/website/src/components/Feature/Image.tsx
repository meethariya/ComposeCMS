import type { ComponentProps } from '@composecms/sdk/types';
import NextImage from 'next/image';
import type { ReactElement } from 'react';

type ImageFieldValue = {
  media_id: string | null;
  alt: string;
  image_url: string | null;
};

type ImageFields = {
  image: ImageFieldValue;
  'alt-text': string;
};

type ImageProps = ComponentProps<ImageFields>;

export default function Image({ fields }: ImageProps): ReactElement | null {
  const { image, 'alt-text': altText } = fields;

  const src = image?.image_url;

  if (!src) {
    return null;
  }

  const alt = altText?.trim() || image.alt || '';

  return (
    <NextImage
      src={src}
      alt={alt}
      loading="lazy"
      style={{
        display: 'block',
        maxWidth: '100%',
        height: 'auto',
      }}
    />
  );
}
