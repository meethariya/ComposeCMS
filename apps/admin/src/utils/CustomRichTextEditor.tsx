'use client';

import { CKEditor } from '@ckeditor/ckeditor5-react';
import { Bold, ClassicEditor, Essentials, Italic, Paragraph } from 'ckeditor5';

import 'ckeditor5/ckeditor5.css';

export interface CustomRichTextEditorProps {
  value?: string;
  onChange?: (value: string) => void;
  disabled?: boolean;
}

export default function CustomRichTextEditor({
  value = '',
  onChange,
  disabled = false,
}: CustomRichTextEditorProps) {
  return (
    <CKEditor
      editor={ClassicEditor}
      disabled={disabled}
      config={{
        licenseKey: process.env.NEXT_PUBLIC_CKEDITOR_LICENSE_KEY ?? 'GPL',
        plugins: [Essentials, Paragraph, Bold, Italic],
        toolbar: ['undo', 'redo', '|', 'bold', 'italic'],
      }}
      data={value}
      onChange={(_, editor) => {
        onChange?.(editor.getData());
      }}
    />
  );
}
