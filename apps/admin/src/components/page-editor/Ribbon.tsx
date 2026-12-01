import Box from '@mui/material/Box';

export function Ribbon() {
  return (
    <Box
      sx={{
        display: 'flex',
        width: '100%',
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
      }}
    ></Box>
  );
}
