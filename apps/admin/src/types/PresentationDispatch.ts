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
      type: 'DELETE';
      placeholderKey: string;
      placementId: string;
    }
  | {
      type: 'MOVE';
      placeholderKey: string;
      placementId: string;
      newIndex: number;
    };

export default PresentationAction;
