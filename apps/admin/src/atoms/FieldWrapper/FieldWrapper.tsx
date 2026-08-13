import EditOffIcon from '@mui/icons-material/EditOff';
import EmergencyIcon from '@mui/icons-material/Emergency';
import HistoryToggleOffIcon from '@mui/icons-material/HistoryToggleOff';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import ShareIcon from '@mui/icons-material/Share';
import { Chip, Tooltip, Typography } from '@mui/material';
import { ReactNode } from 'react';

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
              deleteIcon={<EmergencyIcon color="error" />}
              onDelete={() => {}}
            />
          )}
          {props.disabled && (
            <Chip
              variant="outlined"
              size="small"
              label="Disabled"
              deleteIcon={<EditOffIcon />}
              onDelete={() => {}}
            />
          )}
          {props.isShared && (
            <Chip
              variant="outlined"
              color="primary"
              size="small"
              label="Shared"
              deleteIcon={<ShareIcon color="primary" />}
              onDelete={() => {}}
            />
          )}
          {props.isUnversioned && (
            <Chip
              variant="outlined"
              color="primary"
              size="small"
              label="Unversioned"
              deleteIcon={<HistoryToggleOffIcon color="primary" />}
              onDelete={() => {}}
            />
          )}
        </div>
      </div>
      {props.children}
    </div>
  );
}
