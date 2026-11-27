import type { ComponentProps } from '@composecms/sdk/types';
import NextImage from 'next/image';
import type { ReactElement } from 'react';

type ImageFieldValue = {
  media_id: string | null;
  alt: string;
  image_url: string | null;
};

type MediaTextFields = {
  title: string;
  description: string;
  image: ImageFieldValue;
  'image-position': 'left' | 'right';
};

type MediaTextProps = ComponentProps<MediaTextFields>;

export default function MediaText({ fields }: MediaTextProps): ReactElement | null {
  const { title, description, image, 'image-position': imagePosition } = fields;

  if (!title?.trim() && !description?.trim() && !image?.image_url) {
    return null;
  }

  const imageOnRight = imagePosition === 'right';

  return (
    <section className={`media-text media-text--${imageOnRight ? 'right' : 'left'}`}>
      {image?.image_url && (
        <div className="media-text__image">
          <NextImage src={image.image_url} alt={image.alt || title || ''} loading="lazy" />
        </div>
      )}

      <div className="media-text__content">
        {title?.trim() && <h2>{title}</h2>}
        {description?.trim() && <p>{description}</p>}
      </div>
    </section>
  );
}
