import EditOffIcon from '@mui/icons-material/EditOff';
import EmergencyIcon from '@mui/icons-material/Emergency';
import HistoryToggleOffIcon from '@mui/icons-material/HistoryToggleOff';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import ShareIcon from '@mui/icons-material/Share';
import UpdateIcon from '@mui/icons-material/Update';
import { Chip, Tooltip, Typography } from '@mui/material';
import { ReactNode } from 'react';

import { formattedDate } from '@/utils/DateUtils';
import styles from './FieldWrapper.module.scss';

type Props = {
  children: ReactNode;
  id: string;
  displayName: string;
  name: string;
  description?: string | null;
  isShared: boolean;
  isUnversioned: boolean;
  isRequired: boolean;
  disabled?: boolean;
  updatedAt?: string | null;
};

export default function FieldWrapper(props: Props) {
  return (
    <div className={styles.fieldWrapper}>
      <div className={styles.fieldHeader}>
        <div>
          <div className={styles.displayNameGroup}>
            <Typography variant="body2" component="label" htmlFor={props.id}>
              {props.displayName}
            </Typography>
            {props.description && (
              <Tooltip title={props.description} placement="right">
                <InfoOutlinedIcon fontSize="small" />
              </Tooltip>
            )}
          </div>
          <Typography variant="caption">{props.name}</Typography>
        </div>
        <div className={styles.chipSection}>
          {props.isRequired && (
            <Chip
              variant="outlined"
              color="error"
              size="small"
              label="Required"
              icon={<EmergencyIcon color="error" />}
            />
          )}
          {props.disabled && (
            <Chip variant="outlined" size="small" label="Disabled" icon={<EditOffIcon />} />
          )}
          {props.isShared && (
            <Chip
              variant="outlined"
              color="primary"
              size="small"
              label="Shared"
              icon={<ShareIcon color="primary" />}
            />
          )}
          {props.isUnversioned && (
            <Chip
              variant="outlined"
              color="primary"
              size="small"
              label="Unversioned"
              icon={<HistoryToggleOffIcon color="primary" />}
            />
          )}
          {props.updatedAt && (
            <Chip
              variant="outlined"
              color="primary"
              size="small"
              label={`Updated at: ${formattedDate(new Date(props.updatedAt))}`}
              icon={<UpdateIcon color="primary" />}
            />
          )}
        </div>
      </div>
      {props.children}
    </div>
  );
}
