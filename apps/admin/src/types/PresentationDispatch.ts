import { PlacementOrder } from '@/graphql/mutations/placementMutations.generated';
import { PresentationPlacement } from './__generated__/graphql';

type PresentationAction =
  | {
      type: 'ADD';
      placeholderKey: string;
      placement: PresentationPlacement;
      order: PlacementOrder;
    }
  | {
      type: 'UPDATE';
      placeholderKey: string;
      placementId: string;
      datasource: PresentationPlacement['datasource'];
    }
  | {
      type: 'REORDER';
      placeholderKey: string;
      placementId: string;
      index: number;
    }
  | {
      type: 'DELETE';
      placeholderKey: string;
      placementId: string;
    }
  | {
      type: 'MOVE';
      sourcePlaceholderKey: string;
      placeholderKey: string;
      placementId: string;
      order: PlacementOrder;
    };

export default PresentationAction;
