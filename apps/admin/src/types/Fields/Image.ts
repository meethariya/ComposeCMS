type ImageValue = {
  source: 'url' | 'base64';
  image_url: string | null;
  image_base64: string | null;
  alt: string;
  width: number | null;
  height: number | null;
  ratio: number | null;
};

export default ImageValue;
