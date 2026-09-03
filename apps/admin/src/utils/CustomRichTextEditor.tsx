'use client';

import type FieldProps from '@/types/Fields/FieldProps';
import { CKEditor } from '@ckeditor/ckeditor5-react';
import { FormHelperText } from '@mui/material';
import {
  Alignment,
  AutoImage,
  AutoLink,
  Autosave,
  BalloonToolbar,
  BlockQuote,
  Bold,
  ClassicEditor,
  CloudServices,
  Code,
  CodeBlock,
  EditorConfig,
  Essentials,
  FontBackgroundColor,
  FontColor,
  FontFamily,
  FontSize,
  Fullscreen,
  GeneralHtmlSupport,
  HorizontalLine,
  ImageBlock,
  ImageCaption,
  ImageEditing,
  ImageInline,
  ImageInsertViaUrl,
  ImageStyle,
  ImageTextAlternative,
  ImageToolbar,
  ImageUpload,
  ImageUtils,
  Indent,
  IndentBlock,
  Italic,
  Link,
  LinkImage,
  List,
  MediaEmbed,
  MediaEmbedStyle,
  MediaEmbedToolbar,
  Paragraph,
  SourceEditing,
  Strikethrough,
  Subscript,
  Superscript,
  Table,
  TableToolbar,
  Underline,
} from 'ckeditor5';
import { Controller, useFormContext } from 'react-hook-form';

import '@/assets/scss/Richtext.scss';
import 'ckeditor5/ckeditor5.css';

const editorConfig: EditorConfig = {
  root: {
    placeholder: 'Type or paste your content here!',
  },
  toolbar: {
    items: [
      'undo',
      'redo',
      '|',
      'sourceEditing',
      'fullscreen',
      '|',
      'fontSize',
      'fontFamily',
      'fontColor',
      'fontBackgroundColor',
      '|',
      'bold',
      'italic',
      'underline',
      'strikethrough',
      'subscript',
      'superscript',
      'code',
      '|',
      'horizontalLine',
      'link',
      'mediaEmbed',
      'insertTable',
      'blockQuote',
      'codeBlock',
      '|',
      'alignment',
      '|',
      'bulletedList',
      'numberedList',
      'outdent',
      'indent',
    ],
    shouldNotGroupWhenFull: false,
  },
  plugins: [
    Alignment,
    AutoImage,
    AutoLink,
    Autosave,
    BalloonToolbar,
    BlockQuote,
    Bold,
    CloudServices,
    Code,
    CodeBlock,
    Essentials,
    FontBackgroundColor,
    FontColor,
    FontFamily,
    FontSize,
    Fullscreen,
    GeneralHtmlSupport,
    HorizontalLine,
    ImageBlock,
    ImageCaption,
    ImageEditing,
    ImageInline,
    ImageInsertViaUrl,
    ImageStyle,
    ImageTextAlternative,
    ImageToolbar,
    ImageUpload,
    ImageUtils,
    Indent,
    IndentBlock,
    Italic,
    Link,
    LinkImage,
    List,
    MediaEmbed,
    MediaEmbedStyle,
    MediaEmbedToolbar,
    Paragraph,
    SourceEditing,
    Strikethrough,
    Subscript,
    Superscript,
    Table,
    TableToolbar,
    Underline,
  ],
  licenseKey: process.env.NEXT_PUBLIC_CKEDITOR_LICENSE_KEY ?? 'GPL',
  autosave: {
    waitingTime: 5000,
  },
  balloonToolbar: ['bold', 'italic', '|', 'link', '|', 'bulletedList', 'numberedList'],
  fontFamily: {
    supportAllValues: true,
  },
  fontSize: {
    options: [10, 12, 14, 'default', 18, 20, 22],
    supportAllValues: true,
  },
  fullscreen: {
    onEnterCallback: (container: HTMLElement | undefined | null) => {
      if (!container) return;
      container.classList.add(
        'editor-container',
        'editor-container_classic-editor',
        'editor-container_include-fullscreen',
        'main-container'
      );
    },
  },
  htmlSupport: {
    allow: [
      {
        name: /^.*$/,
        styles: true,
        attributes: true,
        classes: true,
      },
    ],
  },
  image: {
    toolbar: [
      'toggleImageCaption',
      'imageTextAlternative',
      '|',
      'imageStyle:inline',
      'imageStyle:wrapText',
      'imageStyle:breakText',
    ],
  },
  link: {
    addTargetToExternalLinks: true,
    defaultProtocol: 'https://',
    decorators: {
      toggleDownloadable: {
        mode: 'manual',
        label: 'Downloadable',
        attributes: {
          download: 'file',
        },
      },
    },
  },
  mediaEmbed: {
    toolbar: ['mediaEmbed:breakText', 'mediaEmbed:wrapText'],
  },
  table: {
    contentToolbar: ['tableColumn', 'tableRow', 'mergeTableCells'],
  },
};

export default function CustomRichTextEditor(props: FieldProps) {
  const { control } = useFormContext();
  return (
    <Controller
      name={props.name}
      disabled={props.disabled}
      rules={props.rules}
      control={control}
      render={({ field, fieldState }) => {
        return (
          <div className="rich-text-editor">
            <CKEditor
              editor={ClassicEditor}
              config={editorConfig}
              ref={field.ref}
              disabled={field.disabled}
              data={field.value ?? ''}
              onChange={(_, editor) => {
                field.onChange(editor.getData());
              }}
              onBlur={() => {
                field.onBlur();
                props.onBlur?.();
              }}
            />

            {fieldState.error?.message && (
              <FormHelperText error sx={{ marginBottom: '1rem' }}>
                {fieldState.error.message}
              </FormHelperText>
            )}
          </div>
        );
      }}
    />
  );
}
