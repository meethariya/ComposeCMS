import { GetFieldTypesDocument } from '@/graphql/queries/fieldTypes.generated';
import { useQuery } from '@apollo/client/react';

export default function useFieldTypes() {
  const { data, loading, error } = useQuery(GetFieldTypesDocument);

  return {
    fieldTypes: data?.fieldTypes ?? [],
    loading: loading,
    error: error,
  };
}
